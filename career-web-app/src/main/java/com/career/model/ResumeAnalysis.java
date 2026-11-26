package com.career.model;

import jakarta.persistence.*;
import java.time.LocalDateTime;

@Entity
@Table(name = "resume_analyses")
public class ResumeAnalysis {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "user_id", nullable = false)
    private User user;

    @Column(name = "file_name", nullable = false, length = 255)
    private String fileName;

    @Column(name = "file_type", nullable = false, length = 120)
    private String fileType;

    @Lob
    @Column(name = "extracted_text", nullable = false, columnDefinition = "LONGTEXT")
    private String extractedText;

    @Column(name = "top_category", nullable = false, length = 120)
    private String topCategory;

    @Column(name = "top_confidence", nullable = false)
    private double topConfidence;

    @Column(name = "predictions_json", nullable = false, columnDefinition = "TEXT")
    private String predictionsJson;

    @Column(name = "extracted_skills_json", nullable = false, columnDefinition = "TEXT")
    private String extractedSkillsJson;

    @Column(name = "missing_skills_json", nullable = false, columnDefinition = "TEXT")
    private String missingSkillsJson;

    @Column(name = "resume_score", nullable = false)
    private int resumeScore;

    @Column(name = "suggestions_json", nullable = false, columnDefinition = "TEXT")
    private String suggestionsJson;

    @Column(name = "analyzed_at", nullable = false)
    private LocalDateTime analyzedAt;

    public ResumeAnalysis() {
    }

    @PrePersist
    protected void onCreate() {
        if (this.analyzedAt == null) {
            this.analyzedAt = LocalDateTime.now();
        }
    }

    public Long getId() {
        return id;
    }

    public void setId(Long id) {
        this.id = id;
    }

    public User getUser() {
        return user;
    }

    public void setUser(User user) {
        this.user = user;
    }

    public String getFileName() {
        return fileName;
    }

    public void setFileName(String fileName) {
        this.fileName = fileName;
    }

    public String getFileType() {
        return fileType;
    }

    public void setFileType(String fileType) {
        this.fileType = fileType;
    }

    public String getExtractedText() {
        return extractedText;
    }

    public void setExtractedText(String extractedText) {
        this.extractedText = extractedText;
    }

    public String getTopCategory() {
        return topCategory;
    }

    public void setTopCategory(String topCategory) {
        this.topCategory = topCategory;
    }

    public double getTopConfidence() {
        return topConfidence;
    }

    public void setTopConfidence(double topConfidence) {
        this.topConfidence = topConfidence;
    }

    public String getPredictionsJson() {
        return predictionsJson;
    }

    public void setPredictionsJson(String predictionsJson) {
        this.predictionsJson = predictionsJson;
    }

    public String getExtractedSkillsJson() {
        return extractedSkillsJson;
    }

    public void setExtractedSkillsJson(String extractedSkillsJson) {
        this.extractedSkillsJson = extractedSkillsJson;
    }

    public String getMissingSkillsJson() {
        return missingSkillsJson;
    }

    public void setMissingSkillsJson(String missingSkillsJson) {
        this.missingSkillsJson = missingSkillsJson;
    }

    public int getResumeScore() {
        return resumeScore;
    }

    public void setResumeScore(int resumeScore) {
        this.resumeScore = resumeScore;
    }

    public String getSuggestionsJson() {
        return suggestionsJson;
    }

    public void setSuggestionsJson(String suggestionsJson) {
        this.suggestionsJson = suggestionsJson;
    }

    public LocalDateTime getAnalyzedAt() {
        return analyzedAt;
    }

    public void setAnalyzedAt(LocalDateTime analyzedAt) {
        this.analyzedAt = analyzedAt;
    }
}
