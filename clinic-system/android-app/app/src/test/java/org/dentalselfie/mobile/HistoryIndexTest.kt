package org.dentalselfie.mobile

import org.junit.Assert.assertEquals
import org.json.JSONArray
import org.junit.Test

class HistoryIndexTest {
    @Test
    fun deletingEntryRemovesOnlyThatImageRecord() {
        val input = """[{"id":"oldest","image":"oldest.jpg"},{"id":"remove","image":"remove.jpg"},{"id":"newest","image":"newest.jpg"}]"""

        val result = HistoryIndex.withoutEntry(input, "remove")

        val kept = JSONArray(result)
        assertEquals(2, kept.length())
        assertEquals("oldest", kept.getJSONObject(0).getString("id"))
        assertEquals("newest", kept.getJSONObject(1).getString("id"))
    }

    @Test
    fun deletingUnknownEntryLeavesIndexUnchanged() {
        val input = """[{"id":"kept","image":"kept.jpg"}]"""

        val kept = JSONArray(HistoryIndex.withoutEntry(input, "missing"))
        assertEquals(1, kept.length())
        assertEquals("kept", kept.getJSONObject(0).getString("id"))
    }
}
