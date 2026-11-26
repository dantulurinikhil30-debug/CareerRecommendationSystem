package com.career.service;

import com.google.gson.Gson;
import com.google.gson.annotations.SerializedName;

import java.io.IOException;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.List;

public class MlApiClientService {

    private static final String ML_SERVICE_URL = "http://127.0.0.1:8000/api/analyze";
    private final HttpClient httpClient;
    private final Gson gson;

    public MlApiClientService() {
        this.httpClient = HttpClient.newBuilder()
                .version(HttpClient.Version.HTTP_1_1)
                .connectTimeout(Duration.ofSeconds(10))
                .build();
        this.gson = new Gson();
    }

    public static class MlServiceException extends Exception {
        public MlServiceException(String message, Throwable cause) {
            super(message, cause);
        }

        public MlServiceException(String message) {
            super(message);
        }
    }

    public static class AnalyzeRequest {
        @SerializedName("resume_text")
        private final String resumeText;

        @SerializedName("file_name")
        private final String fileName;

        public AnalyzeRequest(String resumeText, String fileName) {
            this.resumeText = resumeText;
            this.fileName = fileName;
        }
    }

    public static class CareerPrediction {
        private String category;
        private double confidence;
        private List<String> roles;

        public String getCategory() {
            return category;
        }

        public double getConfidence() {
            return confidence;
        }

        public List<String> getRoles() {
            return roles;
        }
    }

    public static class MlAnalysisResponse {
        @SerializedName("top_careers")
        private List<CareerPrediction> topCareers;

        @SerializedName("extracted_skills")
        private List<String> extractedSkills;

        @SerializedName("missing_skills")
        private List<String> missingSkills;

        @SerializedName("resume_score")
        private int resumeScore;

        private List<String> suggestions;

        public List<CareerPrediction> getTopCareers() {
            return topCareers;
        }

        public List<String> getExtractedSkills() {
            return extractedSkills;
        }

        public List<String> getMissingSkills() {
            return missingSkills;
        }

        public int getResumeScore() {
            return resumeScore;
        }

        public List<String> getSuggestions() {
            return suggestions;
        }
    }

    public MlAnalysisResponse analyzeResume(String resumeText, String fileName) throws MlServiceException {
        String requestBody = gson.toJson(new AnalyzeRequest(resumeText, fileName));

        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(ML_SERVICE_URL))
                .timeout(Duration.ofSeconds(45))
                .header("Content-Type", "application/json; charset=UTF-8")
                .header("Accept", "application/json")
                .POST(HttpRequest.BodyPublishers.ofString(requestBody, StandardCharsets.UTF_8))
                .build();

        try {
            HttpResponse<String> response = httpClient.send(request, HttpResponse.BodyHandlers.ofString(StandardCharsets.UTF_8));
            if (response.statusCode() < 200 || response.statusCode() >= 300) {
                throw new MlServiceException(
                        "AI analysis service returned HTTP " + response.statusCode() + ": " + response.body());
            }
            MlAnalysisResponse parsed = gson.fromJson(response.body(), MlAnalysisResponse.class);
            if (parsed == null || parsed.getTopCareers() == null || parsed.getTopCareers().isEmpty()) {
                throw new MlServiceException("AI analysis service returned an empty prediction response.");
            }
            return parsed;
        } catch (IOException e) {
            throw new MlServiceException(
                    "Unable to reach the Python AI/ML microservice at " + ML_SERVICE_URL
                            + ". Please ensure the FastAPI server is running on port 8000.", e);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
            throw new MlServiceException("Request to AI/ML microservice was interrupted.", e);
        }
    }
}
