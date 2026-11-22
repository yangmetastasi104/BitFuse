package com.music.bitchord.playback

/**
 * Reads Equalizer APO / AutoEq filter lines, for example:
 * `Filter 1: ON PK Fc 100 Hz Gain -2 dB Q 1.2`
 */
object ParametricEqImport {
    private val filter = Regex(
        """(?i)^\s*(?:filter\s+\d+\s*:\s*)?(on|off)?\s*(PK|PEAKING|PEAK|LS|LSC|LOW\s*SHELF|HS|HSC|HIGH\s*SHELF)\s+Fc\s+([\d.,]+)\s*Hz\s+Gain\s+([+-]?[\d.,]+)\s*dB(?:\s+Q\s+([\d.,]+))?.*$"""
    )

    fun parse(text: String): List<ParametricBand> {
        val parsed = text.lineSequence().mapNotNull { line ->
            val match = filter.matchEntire(line) ?: return@mapNotNull null
            val groups = match.groupValues
            fun number(value: String) = value.replace(',', '.').toFloatOrNull()
            val hz = number(groups[3]) ?: return@mapNotNull null
            val gain = number(groups[4]) ?: return@mapNotNull null
            val q = groups[5].takeIf(String::isNotBlank)?.let(::number) ?: 1f
            if (!hz.isFinite() || !gain.isFinite() || !q.isFinite()) return@mapNotNull null
            val shape = groups[2].uppercase()
            val kind = when {
                shape.startsWith("LS") || shape.contains("LOW") -> FilterKind.LOW_SHELF
                shape.startsWith("HS") || shape.contains("HIGH") -> FilterKind.HIGH_SHELF
                else -> FilterKind.BELL
            }
            ParametricBand(
                frequencyHz = hz.coerceIn(ParametricLayout.MIN_HZ, ParametricLayout.MAX_HZ),
                q = q.coerceIn(ParametricLayout.MIN_Q, ParametricLayout.MAX_Q),
                gainDb = gain.coerceIn(-ParametricLayout.RANGE_DB, ParametricLayout.RANGE_DB),
                enabled = !groups[1].equals("off", ignoreCase = true),
                kind = kind,
            )
        }.take(ParametricLayout.MAX_BANDS).toList()
        require(parsed.isNotEmpty()) { "No supported parametric filters found" }
        return parsed
    }
}
