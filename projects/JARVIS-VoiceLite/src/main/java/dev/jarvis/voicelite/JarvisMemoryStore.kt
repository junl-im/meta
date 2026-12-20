package dev.jarvis.voicelite

import android.content.ContentValues
import android.content.Context
import android.database.sqlite.SQLiteDatabase
import android.database.sqlite.SQLiteOpenHelper

/** Private, versioned store. No speech audio or account data is saved. */
internal class JarvisMemoryStore(private val appContext: Context) : SQLiteOpenHelper(appContext, "jarvis_memory.db", null, 1) {
    data class Entry(val category: String, val packageName: String, val label: String,
                     val explicit: Boolean, val confirmed: Boolean, val frequency: Int, val lastUsed: Long)

    override fun onCreate(db: SQLiteDatabase) {
        db.execSQL("CREATE TABLE preferences (category TEXT NOT NULL, package_name TEXT NOT NULL, label TEXT NOT NULL, explicit INTEGER NOT NULL, confirmed INTEGER NOT NULL, frequency INTEGER NOT NULL DEFAULT 0, last_used INTEGER NOT NULL DEFAULT 0, created_at INTEGER NOT NULL, updated_at INTEGER NOT NULL, PRIMARY KEY(category, package_name))")
    }
    override fun onUpgrade(db: SQLiteDatabase, oldVersion: Int, newVersion: Int) {
        // Future schema changes must migrate rows; never drop personal memories.
    }
    fun entries(category: String? = null): List<Entry> {
        val result = mutableListOf<Entry>()
        readableDatabase.query("preferences", null, if(category == null) null else "category=?",
            if(category == null) null else arrayOf(category), null, null,
            "explicit DESC, confirmed DESC, frequency DESC, last_used DESC").use { cursor ->
            while(cursor.moveToNext()) result += Entry(cursor.getString(cursor.getColumnIndexOrThrow("category")),
                cursor.getString(cursor.getColumnIndexOrThrow("package_name")), cursor.getString(cursor.getColumnIndexOrThrow("label")),
                cursor.getInt(cursor.getColumnIndexOrThrow("explicit")) != 0,
                cursor.getInt(cursor.getColumnIndexOrThrow("confirmed")) != 0,
                cursor.getInt(cursor.getColumnIndexOrThrow("frequency")), cursor.getLong(cursor.getColumnIndexOrThrow("last_used")))
        }
        return result
    }
    fun preferred(category: String): Entry? = entries(category).firstOrNull { it.confirmed }
    fun remember(category: String, packageName: String, label: String) {
        val now = System.currentTimeMillis()
        writableDatabase.beginTransaction()
        try {
            writableDatabase.execSQL("UPDATE preferences SET explicit=0, confirmed=0, updated_at=? WHERE category=?", arrayOf<Any>(now, category))
            val prior = entries(category).firstOrNull { it.packageName == packageName }
            val values = ContentValues().apply {
                put("category", category); put("package_name", packageName); put("label", label)
                put("explicit", 1); put("confirmed", 1); put("frequency", prior?.frequency ?: 0)
                put("last_used", prior?.lastUsed ?: 0); put("created_at", now); put("updated_at", now)
            }
            writableDatabase.insertWithOnConflict("preferences", null, values, SQLiteDatabase.CONFLICT_REPLACE)
            writableDatabase.setTransactionSuccessful()
        } finally { writableDatabase.endTransaction() }
    }
    fun learningEnabled(): Boolean =
        appContext.getSharedPreferences("jarvis_memory", Context.MODE_PRIVATE)
            .getBoolean("learning_enabled", true)
    fun setLearningEnabled(enabled: Boolean) {
        appContext.getSharedPreferences("jarvis_memory", Context.MODE_PRIVATE)
            .edit().putBoolean("learning_enabled", enabled).apply()
    }
    fun recordLaunch(category: String, packageName: String, label: String) {
        if (!learningEnabled()) return
        val now = System.currentTimeMillis()
        val values = ContentValues().apply {
            put("category", category); put("package_name", packageName); put("label", label)
            put("explicit", 0); put("confirmed", 0); put("frequency", 0)
            put("last_used", now); put("created_at", now); put("updated_at", now)
        }
        writableDatabase.insertWithOnConflict("preferences", null, values, SQLiteDatabase.CONFLICT_IGNORE)
        writableDatabase.execSQL("UPDATE preferences SET frequency=frequency+1, last_used=?, updated_at=? WHERE category=? AND package_name=?", arrayOf<Any>(now, now, category, packageName))
    }
    /** Frequent unconfirmed app the user may want as preference. */
    fun candidate(category: String): Entry? =
        entries(category).firstOrNull { !it.confirmed && it.frequency >= 3 }
    fun candidates(): List<Entry> =
        entries().filter { !it.confirmed && it.frequency >= 3 }
            .groupBy { it.category }.values.map { it.first() }
    fun confirmCandidate(category: String, packageName: String) {
        val entry = entries(category).firstOrNull { it.packageName == packageName } ?: return
        remember(category, entry.packageName, entry.label)
    }
    fun setAlias(alias: String, label: String) {
        appContext.getSharedPreferences("jarvis_memory", Context.MODE_PRIVATE)
            .edit().putString("alias:" + alias.lowercase(), label).apply()
    }
    fun aliasTarget(alias: String): String? =
        appContext.getSharedPreferences("jarvis_memory", Context.MODE_PRIVATE)
            .getString("alias:" + alias.lowercase(), null)
    fun aliases(): Map<String, String> =
        appContext.getSharedPreferences("jarvis_memory", Context.MODE_PRIVATE).all
            .filterKeys { it.startsWith("alias:") }
            .mapKeys { it.key.removePrefix("alias:") }
            .mapValues { it.value.toString() }
    fun forget(category: String) = writableDatabase.delete("preferences", "category=?", arrayOf(category))
    fun deleteAll() = writableDatabase.delete("preferences", null, null)
}
