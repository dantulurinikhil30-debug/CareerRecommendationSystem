package com.career.service;

import org.apache.tika.metadata.Metadata;
import org.apache.tika.metadata.TikaCoreProperties;
import org.apache.tika.parser.AutoDetectParser;
import org.apache.tika.parser.ParseContext;
import org.apache.tika.sax.BodyContentHandler;

import java.io.InputStream;

public class TikaParserService {

    private static final int MIN_EXTRACTED_LENGTH = 50;

    public static class ParsedDocument {
        private final String text;
        private final String contentType;

        public ParsedDocument(String text, String contentType) {
            this.text = text;
            this.contentType = contentType;
        }

        public String getText() {
            return text;
        }

        public String getContentType() {
            return contentType;
        }
    }

    public ParsedDocument extractText(InputStream inputStream, String fileName) throws Exception {
        AutoDetectParser parser = new AutoDetectParser();
        BodyContentHandler handler = new BodyContentHandler(-1);
        Metadata metadata = new Metadata();
        if (fileName != null && !fileName.isBlank()) {
            metadata.set(TikaCoreProperties.RESOURCE_NAME_KEY, fileName);
        }

        ParseContext context = new ParseContext();
        parser.parse(inputStream, handler, metadata, context);

        String extracted = handler.toString();
        if (extracted != null) {
            extracted = extracted.replaceAll("\\s+", " ").trim();
        }

        if (extracted == null || extracted.length() < MIN_EXTRACTED_LENGTH) {
            throw new IllegalArgumentException(
                    "Could not extract enough readable text from the uploaded file (minimum "
                            + MIN_EXTRACTED_LENGTH + " characters required). Please upload a valid text-based resume.");
        }

        String contentType = metadata.get(Metadata.CONTENT_TYPE);
        if (contentType == null || contentType.isBlank()) {
            contentType = "application/octet-stream";
        }

        return new ParsedDocument(extracted, contentType);
    }
}
