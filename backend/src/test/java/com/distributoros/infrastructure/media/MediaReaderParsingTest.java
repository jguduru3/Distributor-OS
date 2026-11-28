package com.distributoros.infrastructure.media;

import com.fasterxml.jackson.databind.ObjectMapper;
import org.junit.jupiter.api.Test;

import static org.assertj.core.api.Assertions.assertThat;

class MediaReaderParsingTest {
    final ObjectMapper json = new ObjectMapper();

    @Test void speechResponses() {
        assertThat(MediaReader.parseSpeech(json, "{\"RecognitionStatus\":\"Success\",\"DisplayText\":\"1.5 wire 20 coil, 32A MCB 100 pieces.\"}"))
                .isEqualTo("1.5 wire 20 coil, 32A MCB 100 pieces.");
        assertThat(MediaReader.parseSpeech(json, "{\"RecognitionStatus\":\"NoMatch\"}")).isNull();
        assertThat(MediaReader.parseSpeech(json, "not json")).isNull();
    }

    @Test void visionReadResponses() {
        String r = "{\"readResult\":{\"blocks\":[{\"lines\":[{\"text\":\"Dolo 650 - 40\"},{\"text\":\"Amox 500 x 20\"}]}]}}";
        assertThat(MediaReader.parseRead(json, r)).isEqualTo("Dolo 650 - 40\nAmox 500 x 20");
        assertThat(MediaReader.parseRead(json, "{\"readResult\":{\"blocks\":[]}}")).isNull();
    }
}
