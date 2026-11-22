package com.music.bitchord.playback

import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertFalse
import kotlin.test.assertFails

class ParametricEqImportTest {
    @Test
    fun parsesEqualizerApoAndAutoEqStyleFilters() {
        val bands = ParametricEqImport.parse(
            """
                Preamp: -5 dB
                Filter 1: ON PK Fc 100 Hz Gain -2 dB Q 1.2
                Filter 2: ON LS Fc 40 Hz Gain 3 dB Q 0.7
                Filter 3: OFF HS Fc 10000 Hz Gain 2 dB
            """.trimIndent(),
        )
        assertEquals(3, bands.size)
        assertEquals(100f, bands[0].frequencyHz)
        assertEquals(-2f, bands[0].gainDb)
        assertEquals(FilterKind.LOW_SHELF, bands[1].kind)
        assertEquals(0.7f, bands[1].q)
        assertFalse(bands[2].enabled)
        assertEquals(FilterKind.HIGH_SHELF, bands[2].kind)
    }

    @Test
    fun rejectsFilesWithoutSupportedFilters() {
        assertFails { ParametricEqImport.parse("Preamp: -5 dB\nnot an EQ filter") }
    }
}
