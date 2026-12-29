module io.github.prrvchr.uno.juda {
    requires transitive io.github.prrvchr.unohelper;
    requires transitive org.libreoffice.uno;
    requires org.json;

    exports io.github.prrvchr.uno.juda;
    exports com.sun.star.juda;
}