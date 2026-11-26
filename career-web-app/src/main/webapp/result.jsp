<%@ page contentType="text/html;charset=UTF-8" language="java" %>
<%@ page import="com.career.dao.ResumeAnalysisDao" %>
<%@ page import="com.career.model.ResumeAnalysis" %>
<%@ page import="com.career.model.User" %>
<%@ page import="com.career.service.MlApiClientService.CareerPrediction" %>
<%@ page import="com.google.gson.Gson" %>
<%@ page import="com.google.gson.reflect.TypeToken" %>
<%@ page import="java.lang.reflect.Type" %>
<%@ page import="java.time.format.DateTimeFormatter" %>
<%@ page import="java.util.List" %>
<%@ page import="java.util.Optional" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%
    User currentUser = (User) session.getAttribute("loggedInUser");
    if (currentUser == null) {
        response.sendRedirect(request.getContextPath() + "/login.jsp");
        return;
    }

    String idParam = request.getParameter("id");
    ResumeAnalysis analysis = null;
    if (idParam != null) {
        try {
            Long analysisId = Long.parseLong(idParam.trim());
            Optional<ResumeAnalysis> opt = new ResumeAnalysisDao().findByIdAndUserId(analysisId, currentUser.getId());
            if (opt.isPresent()) {
                analysis = opt.get();
            }
        } catch (NumberFormatException ignored) {
        }
    }

    if (analysis == null) {
        response.sendRedirect(request.getContextPath() + "/history");
        return;
    }

    Gson gson = new Gson();
    Type predListType = new TypeToken<List<CareerPrediction>>() {}.getType();
    Type strListType = new TypeToken<List<String>>() {}.getType();

    List<CareerPrediction> predictions = gson.fromJson(analysis.getPredictionsJson(), predListType);
    List<String> extractedSkills = gson.fromJson(analysis.getExtractedSkillsJson(), strListType);
    List<String> missingSkills = gson.fromJson(analysis.getMissingSkillsJson(), strListType);
    List<String> suggestions = gson.fromJson(analysis.getSuggestionsJson(), strListType);

    int score = analysis.getResumeScore();
    String scoreClass = score >= 75 ? "score-high" : (score >= 50 ? "score-mid" : "score-low");
    String scoreLabel = score >= 75 ? "Strong Resume" : (score >= 50 ? "Competitive" : "Needs Improvement");
    DateTimeFormatter fmt = DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm");
%>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Analysis Report - CareerAI</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.min.css" rel="stylesheet">
    <link href="${pageContext.request.contextPath}/css/styles.css" rel="stylesheet">
    <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.3/dist/chart.umd.min.js"></script>
</head>
<body>
<%@ include file="/WEB-INF/jspf/navbar.jspf" %>

<div class="container py-4">
    <div class="d-flex flex-wrap justify-content-between align-items-center mb-4 gap-2">
        <div>
            <h2 class="fw-bold mb-1">Career Analysis Report</h2>
            <p class="text-muted mb-0">
                <i class="bi bi-file-earmark-text me-1"></i><strong><%= analysis.getFileName() %></strong>
                &bull; Analyzed on <%= analysis.getAnalyzedAt().format(fmt) %>
            </p>
        </div>
        <div class="d-flex gap-2">
            <a href="${pageContext.request.contextPath}/dashboard.jsp" class="btn btn-primary">
                <i class="bi bi-plus-lg me-1"></i>New Scan
            </a>
            <a href="${pageContext.request.contextPath}/history" class="btn btn-outline-secondary">
                <i class="bi bi-clock-history me-1"></i>History
            </a>
        </div>
    </div>

    <div class="row g-4 mb-4">
        <!-- Resume Strength Score -->
        <div class="col-lg-4">
            <div class="card border-0 shadow-sm rounded-4 h-100 text-center p-4">
                <h5 class="fw-bold mb-3">Resume Strength Score</h5>
                <div class="score-circle <%= scoreClass %> mb-3">
                    <span class="fs-1 fw-bold"><%= score %></span>
                    <span class="small text-muted">/ 100</span>
                </div>
                <h6 class="fw-semibold mb-2"><%= scoreLabel %></h6>
                <div class="progress mb-3" style="height: 10px;">
                    <div class="progress-bar <%= score >= 75 ? "bg-success" : (score >= 50 ? "bg-primary" : "bg-warning") %>"
                         role="progressbar" style="width: <%= score %>%" aria-valuenow="<%= score %>"
                         aria-valuemin="0" aria-valuemax="100"></div>
                </div>
                <p class="text-muted small mb-0">
                    Top Match: <strong class="text-dark"><%= analysis.getTopCategory() %></strong>
                    (<%= String.format("%.1f%%", analysis.getTopConfidence()) %>)
                </p>
            </div>
        </div>

        <!-- Top 3 Career Probabilities Chart.js -->
        <div class="col-lg-8">
            <div class="card border-0 shadow-sm rounded-4 h-100 p-4">
                <h5 class="fw-bold mb-3"><i class="bi bi-bar-chart-fill me-2 text-primary"></i>Top 3 Career Match Probabilities</h5>
                <div style="height: 240px;">
                    <canvas id="careerChart"></canvas>
                </div>
            </div>
        </div>
    </div>

    <!-- Recommended Roles per Top Category -->
    <div class="card border-0 shadow-sm rounded-4 mb-4 p-4">
        <h5 class="fw-bold mb-3"><i class="bi bi-briefcase-fill me-2 text-primary"></i>Recommended Job Roles</h5>
        <div class="row g-3">
            <% for (int i = 0; i < predictions.size(); i++) {
                CareerPrediction pred = predictions.get(i);
            %>
                <div class="col-md-4">
                    <div class="border rounded-3 p-3 h-100 bg-light">
                        <div class="d-flex justify-content-between align-items-center mb-2">
                            <span class="fw-bold">#<%= (i + 1) %> <%= pred.getCategory() %></span>
                            <span class="badge bg-primary"><%= String.format("%.1f%%", pred.getConfidence()) %></span>
                        </div>
                        <ul class="list-unstyled mb-0 small text-muted">
                            <% if (pred.getRoles() != null) {
                                for (String role : pred.getRoles()) { %>
                                    <li><i class="bi bi-check2 text-success me-1"></i><%= role %></li>
                            <%  }
                               } %>
                        </ul>
                    </div>
                </div>
            <% } %>
        </div>
    </div>

    <!-- Skills Breakdown -->
    <div class="row g-4 mb-4">
        <div class="col-md-6">
            <div class="card border-0 shadow-sm rounded-4 h-100 p-4">
                <h5 class="fw-bold mb-3 text-success">
                    <i class="bi bi-check-circle-fill me-2"></i>Extracted Skills (<%= extractedSkills.size() %>)
                </h5>
                <div class="d-flex flex-wrap gap-2">
                    <% if (extractedSkills.isEmpty()) { %>
                        <p class="text-muted small mb-0">No recognized skills were detected.</p>
                    <% } else {
                        for (String skill : extractedSkills) { %>
                            <span class="badge bg-success bg-opacity-10 text-success border border-success border-opacity-25 skill-badge">
                                <%= skill %>
                            </span>
                    <%  }
                       } %>
                </div>
            </div>
        </div>

        <div class="col-md-6">
            <div class="card border-0 shadow-sm rounded-4 h-100 p-4">
                <h5 class="fw-bold mb-3 text-danger">
                    <i class="bi bi-exclamation-circle-fill me-2"></i>Missing Skill Gaps (<%= missingSkills.size() %>)
                </h5>
                <div class="d-flex flex-wrap gap-2">
                    <% if (missingSkills.isEmpty()) { %>
                        <p class="text-success small mb-0">Great job! Your resume covers all core skills for this category.</p>
                    <% } else {
                        for (String skill : missingSkills) { %>
                            <span class="badge bg-warning bg-opacity-25 text-dark border border-warning skill-badge">
                                <%= skill %>
                            </span>
                    <%  }
                       } %>
                </div>
            </div>
        </div>
    </div>

    <!-- Actionable Suggestions -->
    <div class="card border-0 shadow-sm rounded-4 mb-4 p-4">
        <h5 class="fw-bold mb-3"><i class="bi bi-lightbulb-fill me-2 text-warning"></i>Actionable Improvement Suggestions</h5>
        <ul class="list-group list-group-flush">
            <% for (String tip : suggestions) { %>
                <li class="list-group-item px-0">
                    <i class="bi bi-arrow-right-circle-fill text-primary me-2"></i><%= tip %>
                </li>
            <% } %>
        </ul>
    </div>
</div>

<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js"></script>
<script>
    const predictionsData = <%= analysis.getPredictionsJson() %>;
    const labels = predictionsData.map(p => p.category);
    const values = predictionsData.map(p => p.confidence);

    const ctx = document.getElementById('careerChart').getContext('2d');
    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Match Confidence (%)',
                data: values,
                backgroundColor: ['#0d6efd', '#20c997', '#6c757d'],
                borderRadius: 8,
                barThickness: 34
            }]
        },
        options: {
            indexAxis: 'y',
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                x: {
                    beginAtZero: true,
                    max: 100,
                    ticks: {
                        callback: (val) => val + '%'
                    }
                }
            },
            plugins: {
                legend: { display: false },
                tooltip: {
                    callbacks: {
                        label: (ctx) => ctx.parsed.x + '% confidence'
                    }
                }
            }
        }
    });
</script>
</body>
</html>
