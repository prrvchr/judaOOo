/*
╔════════════════════════════════════════════════════════════════════════════════════╗
║                                                                                    ║
║   Copyright (c) 2020-25 https://prrvchr.github.io                                  ║
║                                                                                    ║
║   Permission is hereby granted, free of charge, to any person obtaining            ║
║   a copy of this software and associated documentation files (the "Software"),     ║
║   to deal in the Software without restriction, including without limitation        ║
║   the rights to use, copy, modify, merge, publish, distribute, sublicense,         ║
║   and/or sell copies of the Software, and to permit persons to whom the Software   ║
║   is furnished to do so, subject to the following conditions:                      ║
║                                                                                    ║
║   The above copyright notice and this permission notice shall be included in       ║
║   all copies or substantial portions of the Software.                              ║
║                                                                                    ║
║   THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND,                  ║
║   EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES                  ║
║   OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.        ║
║   IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY             ║
║   CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT,             ║
║   TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE       ║
║   OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.                                    ║
║                                                                                    ║
╚════════════════════════════════════════════════════════════════════════════════════╝
*/
package io.github.prrvchr.uno.juda;

import com.sun.star.awt.AsyncCallback;
import com.sun.star.awt.XCallback;
import com.sun.star.awt.XRequestCallback;
import com.sun.star.container.XNameAccess;
import com.sun.star.juda.ServerState;
import com.sun.star.juda.XJudaListener;
import com.sun.star.juda.XJudaServer;
import com.sun.star.lang.EventObject;
import com.sun.star.lang.XServiceInfo;
import com.sun.star.lib.uno.helper.ComponentBase;
import com.sun.star.uno.Any;
import com.sun.star.uno.AnyConverter;
import com.sun.star.uno.UnoRuntime;
import com.sun.star.uno.XComponentContext;

import io.github.prrvchr.uno.helper.UnoHelper;

import org.json.JSONObject;

import java.io.File;
import java.io.InputStream;
import java.lang.annotation.Annotation;
import java.lang.reflect.Constructor;
import java.lang.reflect.Method;
import java.net.HttpURLConnection;
import java.net.URI;
import java.net.URL;
import java.net.URLClassLoader;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.ArrayList;
import java.util.Enumeration;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.concurrent.Executors;
import java.util.concurrent.ScheduledExecutorService;
import java.util.concurrent.ScheduledFuture;
import java.util.concurrent.TimeUnit;
import java.util.jar.JarEntry;
import java.util.jar.JarFile;


public final class JudaServer
    extends ComponentBase
    implements XServiceInfo,
               XJudaServer {

    private static final String mImplementationName = JudaServer.class.getName();
    private static final String[] m_serviceNames = { "com.sun.star.juda.JudaServer" };
    public static final String EXTENSION_ID = "io.github.prrvchr.judaOOo";
    private static final String CONFIG_PATH = "/io.github.prrvchr.judaOOo/Server";

    private static Process judaProcess = null;
    private static int activePort = 8080;
    private static volatile boolean stopRequested = false;

    private static volatile ServerState currentState = ServerState.STOPPED;
    private static volatile int currentCode = 0;
    private static volatile String currentDetail = "";

    private static String cachedMetadataJson = null;
    private static boolean shutdownHookRegistered = false;

    private static final CopyOnWriteArrayList<XJudaListener> listeners = new CopyOnWriteArrayList<>();
    private static final ScheduledExecutorService readinessScheduler = Executors.newSingleThreadScheduledExecutor(r -> {
        Thread t = new Thread(r, "JudaReadinessPoller");
        t.setDaemon(true);
        return t;
    });

    private static ScheduledFuture<?> readinessTask = null;

    private final XComponentContext m_xContext;

    public JudaServer(XComponentContext context) {
        m_xContext = context;
        registerShutdownHook();
    }

    private static synchronized void registerShutdownHook() {
        if (!shutdownHookRegistered) {
            Runtime.getRuntime().addShutdownHook(new Thread(() -> {
                stopRequested = true;
                if (judaProcess != null && judaProcess.isAlive()) {
                    judaProcess.destroy();
                    try {
                        if (!judaProcess.waitFor(3, TimeUnit.SECONDS)) {
                            judaProcess.destroyForcibly();
                        }
                    } catch (InterruptedException ignored) {
                        judaProcess.destroyForcibly();
                    }
                }
            }));
            shutdownHookRegistered = true;
        }
    }

    @Override
    public String getImplementationName() {
        return mImplementationName;
    }

    @Override
    public boolean supportsService(String sService) {
        for (String name : m_serviceNames) {
            if (name.equals(sService)) {
                return true;
            }
        }
        return false;
    }

    @Override
    public String[] getSupportedServiceNames() {
        return m_serviceNames;
    }

    // --- Gestion des Listeners et notification sur le thread principal ---

    @Override
    public void addServerListener(XJudaListener listener) {
        if (listener != null) {
            listeners.addIfAbsent(listener);
        }
    }

    @Override
    public void removeServerListener(XJudaListener listener) {
        if (listener != null) {
            listeners.remove(listener);
        }
    }

    private void updateState(ServerState state, int code, String detail) {
        final String safeDetail = (detail != null) ? detail : "";
        currentState = state;
        currentCode = code;
        currentDetail = safeDetail;

        if (listeners.isEmpty()) {
            return;
        }
        try {
            XRequestCallback asyncCallback = AsyncCallback.create(m_xContext);
            asyncCallback.addCallback(new XCallback() {
                @Override
                public void notify(Object aData) {
                    for (XJudaListener listener : listeners) {
                        try {
                            listener.onStateChanged(state, code, safeDetail);
                        } catch (Exception e) {
                            listeners.remove(listener);
                        }
                    }
                }
            }, Any.VOID);
        } catch (Exception e) {
            for (XJudaListener listener : listeners) {
                try {
                    listener.onStateChanged(state, code, safeDetail);
                } catch (Exception ignored) {
                    listeners.remove(listener);
                }
            }
        }
    }

    // --- Implémentation de XJudaServer ---

    @Override
    public synchronized boolean startServer(String configDir) {
        if (isRunning()) {
            updateState(currentState, currentCode, currentDetail);
            return true;
        }

        try {
            // 1. Lire la configuration depuis /io.github.prrvchr.judaOOo/Server
            XNameAccess serverConfig = UnoHelper.getFlatConfig(m_xContext, CONFIG_PATH);
            int port = AnyConverter.toInt(serverConfig.getByName("Port"));
            String mainClass = AnyConverter.toString(serverConfig.getByName("MainClass"));
            String[] jvmOptions = (String[]) AnyConverter.toObject(String[].class, serverConfig.getByName("JvmOptions"));

            // 2. Localiser le dossier d'installation de l'extension
            String extUrl = UnoHelper.getPackageLocation(m_xContext, EXTENSION_ID);
            if (extUrl == null || extUrl.isEmpty()) {
                updateState(ServerState.ERROR, -1, EXTENSION_ID);
                return false;
            }
            File extDir = new File(new URI(extUrl));
            File serverLibDir = new File(extDir, "server/lib");
            File pluginDir = new File(extDir, "server/plugin");

            // 3. Localiser l'exécutable Java actif de LibreOffice
            String javaHome = System.getProperty("java.home");
            String osName = System.getProperty("os.name").toLowerCase();
            String javaBin = osName.contains("win") ? "java.exe" : "java";
            File javaExe = Paths.get(javaHome, "bin", javaBin).toFile();

            if (!javaExe.exists()) {
                updateState(ServerState.ERROR, -2, javaExe.getAbsolutePath());
                return false;
            }

            // 4. Générer config.properties et préparer les répertoires dans configDir
            Path cfgPath = Paths.get(configDir);
            Path dataDir = cfgPath.resolve("data");
            Files.createDirectories(cfgPath);
            Files.createDirectories(cfgPath.resolve("catalog"));
            ensureDefaultCatalogs(cfgPath);
            Files.createDirectories(dataDir);

            writeServerProperties(serverConfig, cfgPath, port);

            File configProperties = cfgPath.resolve("config.properties").toFile();
            File logFile = cfgPath.resolve("juda-server.log").toFile();

            // 5. Construire la commande JVM
            List<String> command = new ArrayList<>();
            command.add(javaExe.getAbsolutePath());

            if (jvmOptions != null) {
                for (String opt : jvmOptions) {
                    if (opt != null && !opt.trim().isEmpty()) {
                        command.add(opt.trim());
                    }
                }
            }

            // Propriétés de nœud passées directement en arguments système -D (lues nativement par Airlift NodeConfig)
            command.add("-Dnode.data-dir=" + dataDir.toAbsolutePath().toString());
            appendNodeSystemProperties(serverConfig, command);

            command.add("-Dconfig=" + configProperties.getAbsolutePath());
            command.add("-Dplugin.dir=" + pluginDir.getAbsolutePath());
            command.add("-Dcatalog.config-dir=" + cfgPath.resolve("catalog").toAbsolutePath().toString());
            command.add("-cp");
            command.add(serverLibDir.getAbsolutePath() + File.separator + "*");
            command.add(mainClass);

            ProcessBuilder pb = new ProcessBuilder(command);
            pb.directory(cfgPath.toFile());
            pb.redirectErrorStream(true);
            pb.redirectOutput(logFile);

            stopRequested = false;
            activePort = port;

            judaProcess = pb.start();
            final Process startedProcess = judaProcess;

            updateState(ServerState.STARTING, port, "");

            // 6. Surveillance immédiate de fin de processus (arrêt ou crash) via onExit()
            startedProcess.onExit().thenAccept(proc -> {
                synchronized (JudaServer.class) {
                    if (judaProcess == proc) {
                        judaProcess = null;
                        cancelReadinessTask();
                        if (stopRequested) {
                            updateState(ServerState.STOPPED, 0, "");
                        } else {
                            updateState(ServerState.ERROR, proc.exitValue(), logFile.getAbsolutePath());
                        }
                    }
                }
            });

            // 7. Surveillance de disponibilité HTTP (/v1/info) en arrière-plan
            startReadinessPoller(startedProcess, port);

            return true;

        } catch (Exception e) {
            judaProcess = null;
            updateState(ServerState.ERROR, -3, e.getMessage());
            return false;
        }
    }

    private void ensureDefaultCatalogs(Path cfgPath) throws Exception {
        Path catalogDir = cfgPath.resolve("catalog");
        Files.createDirectories(catalogDir);

        // 1. Vérifier s'il existe déjà au moins un fichier .properties actif dans catalog/
        boolean hasAnyCatalog = false;
        try (var stream = Files.list(catalogDir)) {
            hasAnyCatalog = stream.anyMatch(p -> p.getFileName().toString().endsWith(".properties"));
        }

        // Si l'utilisateur a déjà ses propres catalogues, on ne touche à rien
        if (hasAnyCatalog) {
            return;
        }

        // 2. Créer les catalogues natifs sans configuration externe (memory, tpch, tpcds)
        for (String builtin : new String[] { "memory", "tpch", "tpcds" }) {
            Path propFile = catalogDir.resolve(builtin + ".properties");
            Files.writeString(propFile, "connector.name=" + builtin + "\n", StandardCharsets.UTF_8);
        }

        // 3. Créer le dossier sqlite/ et le catalogue sqlite.properties par défaut
        Path sqliteDir = cfgPath.resolve("sqlite");
        Files.createDirectories(sqliteDir);
        String dbUri = sqliteDir.resolve("juda.db").toUri().toString();

        String sqliteContent =
            "connector.name=sqlite\n" +
            "connection-url=jdbc:sqlite:" + dbUri + "\n" +
            "connection-user=SA\n" +
            "connection-password=\n" +
            "sqlite.include-system-tables=true\n";

        Files.writeString(catalogDir.resolve("sqlite.properties"), sqliteContent, StandardCharsets.UTF_8);
    }

    private void startReadinessPoller(Process targetProcess, int port) {
        cancelReadinessTask();
        readinessTask = readinessScheduler.scheduleWithFixedDelay(() -> {
            if (!targetProcess.isAlive() || stopRequested) {
                cancelReadinessTask();
                return;
            }
            if (checkHttpReady(port)) {
                cancelReadinessTask();
                updateState(ServerState.RUNNING, port, "http://localhost:" + port);
            }
        }, 400, 400, TimeUnit.MILLISECONDS);
    }

    private static void cancelReadinessTask() {
        if (readinessTask != null && !readinessTask.isDone()) {
            readinessTask.cancel(false);
            readinessTask = null;
        }
    }

    private static boolean checkHttpReady(int port) {
        try {
            URL url = new URI("http://localhost:" + port + "/v1/info").toURL();
            HttpURLConnection conn = (HttpURLConnection) url.openConnection();
            conn.setRequestMethod("GET");
            conn.setConnectTimeout(250);
            conn.setReadTimeout(250);

            if (conn.getResponseCode() == 200) {
                try (InputStream is = conn.getInputStream()) {
                    String body = new String(is.readAllBytes(), StandardCharsets.UTF_8);
                    JSONObject info = new JSONObject(body);
                    // Si la clé "starting" est absente (Trino récent), HTTP 200 suffit à confirmer que le serveur est prêt
                    return !info.optBoolean("starting", false);
                }
            }
        } catch (Exception ignored) {
        }
        return false;
    }

    @Override
    public synchronized void stopServer() {
        stopRequested = true;
        cancelReadinessTask();
        if (judaProcess != null) {
            if (judaProcess.isAlive()) {
                updateState(ServerState.STOPPING, activePort, "");
                judaProcess.destroy();
                try {
                    if (!judaProcess.waitFor(5, TimeUnit.SECONDS)) {
                        judaProcess.destroyForcibly();
                    }
                } catch (InterruptedException e) {
                    judaProcess.destroyForcibly();
                    Thread.currentThread().interrupt();
                }
            }
            judaProcess = null;
        }
        updateState(ServerState.STOPPED, 0, "");
    }

    @Override
    public synchronized boolean isRunning() {
        return judaProcess != null && judaProcess.isAlive();
    }

    @Override
    public boolean isReady() {
        return isRunning() && currentState == ServerState.RUNNING;
    }

    @Override
    public ServerState getState() {
        return currentState;
    }

    @Override
    public int getStateCode() {
        return currentCode;
    }

    @Override
    public String getStateDetail() {
        return currentDetail;
    }

    @Override
    protected void postDisposing() {
        EventObject event = new EventObject(this);
        for (XJudaListener listener : listeners) {
            try {
                listener.disposing(event);
            } catch (Exception ignored) {
            }
        }
        listeners.clear();
        super.postDisposing();
    }

    // --- Génération de config.properties et injection des propriétés de nœud ---

    private void writeServerProperties(XNameAccess serverConfig, Path cfgPath, int port) throws Exception {
        List<String> lines = new ArrayList<>();
        lines.add("http-server.http.port=" + port);

        Object propsObj = serverConfig.getByName("ServerProperties");
        XNameAccess serverProps = UnoRuntime.queryInterface(XNameAccess.class, propsObj);
        if (serverProps != null) {
            for (String key : serverProps.getElementNames()) {
                XNameAccess entry = UnoRuntime.queryInterface(XNameAccess.class, serverProps.getByName(key));
                String val = AnyConverter.toString(entry.getByName("Value"));
                if (val != null) {
                    val = val.replace("${port}", String.valueOf(port));
                    lines.add(key + "=" + val);
                }
            }
        }
        Files.write(cfgPath.resolve("config.properties"), lines, StandardCharsets.UTF_8);
    }

    private void appendNodeSystemProperties(XNameAccess serverConfig, List<String> command) throws Exception {
        Object propsObj = serverConfig.getByName("NodeProperties");
        XNameAccess nodeProps = UnoRuntime.queryInterface(XNameAccess.class, propsObj);
        if (nodeProps != null) {
            for (String key : nodeProps.getElementNames()) {
                XNameAccess entry = UnoRuntime.queryInterface(XNameAccess.class, nodeProps.getByName(key));
                String val = AnyConverter.toString(entry.getByName("Value"));
                if (val != null && !val.trim().isEmpty()) {
                    command.add("-D" + key + "=" + val.trim());
                }
            }
        }
    }

    // --- Introspection des *Config.class des plugins via org.json ---

    @Override
    public synchronized String getConnectorsMetadata() {
        if (cachedMetadataJson != null) {
            return cachedMetadataJson;
        }

        try {
            String extUrl = UnoHelper.getPackageLocation(m_xContext, EXTENSION_ID);
            File extDir = new File(new URI(extUrl));
            File pluginRoot = new File(extDir, "server/plugin");

            if (!pluginRoot.isDirectory()) {
                return "{}";
            }

            Map<String, Map<String, PropertyInfo>> allConnectors = new LinkedHashMap<>();
            File[] pluginDirs = pluginRoot.listFiles(File::isDirectory);
            if (pluginDirs != null) {
                for (File connectorDir : pluginDirs) {
                    String connectorName = connectorDir.getName();
                    Map<String, PropertyInfo> props = inspectPluginDirectory(connectorDir);
                    allConnectors.put(connectorName, props);
                }
            }

            cachedMetadataJson = serializeToJson(allConnectors);
            return cachedMetadataJson;

        } catch (Exception e) {
            String msg = (e.getMessage() != null) ? e.getMessage() : e.toString();
            return new JSONObject().put("error", msg).toString();
        }
    }

    private static class PropertyInfo {
        final boolean required;
        final String defaultValue;
        final String description;

        PropertyInfo(boolean required, String defaultValue, String description) {
            this.required = required;
            this.defaultValue = defaultValue;
            this.description = description;
        }
    }

    private Map<String, PropertyInfo> inspectPluginDirectory(File connectorDir) throws Exception {
        Map<String, PropertyInfo> result = new LinkedHashMap<>();
        File[] jars = connectorDir.listFiles((dir, name) -> name.endsWith(".jar"));
        if (jars == null || jars.length == 0) {
            return result;
        }

        List<URL> urls = new ArrayList<>();
        for (File jar : jars) {
            urls.add(jar.toURI().toURL());
        }

        try (URLClassLoader loader = new URLClassLoader(urls.toArray(new URL[0]), ClassLoader.getPlatformClassLoader())) {
            Class<?> configAnnotClass = loadClassSafe(loader, "io.airlift.configuration.Config");
            Class<?> descAnnotClass = loadClassSafe(loader, "io.airlift.configuration.ConfigDescription");
            Class<?> notNullClass = loadClassSafe(loader, "jakarta.validation.constraints.NotNull");

            if (configAnnotClass == null) {
                return result;
            }

            Method configValueMethod = configAnnotClass.getMethod("value");
            Method descValueMethod = (descAnnotClass != null) ? descAnnotClass.getMethod("value") : null;

            // 2. Inspecter toutes les classes *Config.class spécifiques au connecteur
            for (File jar : jars) {
                String jarName = jar.getName();
                if (!jarName.startsWith("trino-") && !jarName.startsWith("io.trino_trino-")) {
                    continue;
                }
                try (JarFile jarFile = new JarFile(jar)) {
                    Enumeration<JarEntry> entries = jarFile.entries();
                    while (entries.hasMoreElements()) {
                        JarEntry entry = entries.nextElement();
                        String entryName = entry.getName();
                        if (entryName.endsWith("Config.class") && !entryName.contains("$")) {
                            String className = entryName.replace('/', '.').replace(".class", "");
                            Class<?> clazz = loadClassSafe(loader, className);
                            if (clazz != null) {
                                inspectConfigClass(clazz, configAnnotClass, descAnnotClass, notNullClass,
                                                   configValueMethod, descValueMethod, result);
                            }
                        }
                    }
                }
            }
        }
        return result;
    }

    private void inspectConfigClass(Class<?> clazz,
                                    Class<?> configAnnotClass,
                                    Class<?> descAnnotClass,
                                    Class<?> notNullClass,
                                    Method configValueMethod,
                                    Method descValueMethod,
                                    Map<String, PropertyInfo> result) throws Exception {
        Method[] methods;
        try {
            methods = clazz.getMethods();
        } catch (Throwable ignored) {
            return;
        }

        Object defaultInstance = instantiateSafe(clazz);

        for (Method m : methods) {
            Annotation cfgAnnot = getAnnotationSafe(m, configAnnotClass);
            if (cfgAnnot != null) {
                String propName = (String) configValueMethod.invoke(cfgAnnot);
                String description = "";
                if (descAnnotClass != null) {
                    Annotation descAnnot = getAnnotationSafe(m, descAnnotClass);
                    if (descAnnot != null) {
                        description = (String) descValueMethod.invoke(descAnnot);
                    }
                }
                boolean required = (notNullClass != null && isRequired(clazz, m, notNullClass));
                String defaultVal = extractDefaultValue(clazz, m, defaultInstance);

                result.put(propName, new PropertyInfo(required, defaultVal, description));
            }
        }
    }

    private static Class<?> loadClassSafe(ClassLoader loader, String name) {
        try {
            return Class.forName(name, false, loader);
        } catch (Throwable ignored) {
            return null;
        }
    }

    private static Object instantiateSafe(Class<?> clazz) {
        try {
            Constructor<?> ctor = clazz.getDeclaredConstructor();
            ctor.setAccessible(true);
            return ctor.newInstance();
        } catch (Throwable ignored) {
            return null;
        }
    }

    @SuppressWarnings("unchecked")
    private static Annotation getAnnotationSafe(Method m, Class<?> annotClass) {
        try {
            return m.getAnnotation((Class<? extends Annotation>) annotClass);
        } catch (Throwable ignored) {
            return null;
        }
    }

    @SuppressWarnings("unchecked")
    private static boolean isRequired(Class<?> clazz, Method setter, Class<?> notNullClass) {
        try {
            Class<? extends Annotation> nn = (Class<? extends Annotation>) notNullClass;
            if (setter.isAnnotationPresent(nn)) {
                return true;
            }
            Method getter = findGetterForSetter(clazz, setter);
            return getter != null && getter.isAnnotationPresent(nn);
        } catch (Throwable ignored) {
            return false;
        }
    }

    private static String extractDefaultValue(Class<?> clazz, Method setter, Object instance) {
        if (instance == null) {
            return "";
        }
        try {
            Method getter = findGetterForSetter(clazz, setter);
            if (getter != null) {
                getter.setAccessible(true);
                Object val = getter.invoke(instance);
                return (val != null) ? String.valueOf(val) : "";
            }
        } catch (Throwable ignored) {
        }
        return "";
    }

    private static Method findGetterForSetter(Class<?> clazz, Method setter) {
        String name = setter.getName();
        if (!name.startsWith("set") || name.length() <= 3) {
            return null;
        }
        String suffix = name.substring(3);
        try {
            return clazz.getMethod("get" + suffix);
        } catch (NoSuchMethodException e1) {
            try {
                return clazz.getMethod("is" + suffix);
            } catch (NoSuchMethodException e2) {
                return null;
            }
        }
    }

    private static String serializeToJson(Map<String, Map<String, PropertyInfo>> data) {
        JSONObject root = new JSONObject();
        for (Map.Entry<String, Map<String, PropertyInfo>> connEntry : data.entrySet()) {
            JSONObject connObj = new JSONObject();
            for (Map.Entry<String, PropertyInfo> propEntry : connEntry.getValue().entrySet()) {
                PropertyInfo info = propEntry.getValue();
                JSONObject propObj = new JSONObject();
                propObj.put("required", info.required);
                propObj.put("default", info.defaultValue);
                propObj.put("description", info.description);
                connObj.put(propEntry.getKey(), propObj);
            }
            root.put(connEntry.getKey(), connObj);
        }
        return root.toString(2);
    }
}
