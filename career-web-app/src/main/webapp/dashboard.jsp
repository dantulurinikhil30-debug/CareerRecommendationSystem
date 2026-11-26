<%@ page contentType="text/html;charset=UTF-8" language="java" %>
<%@ page import="com.career.dao.ResumeAnalysisDao" %>
<%@ page import="com.career.model.ResumeAnalysis" %>
<%@ page import="com.career.model.User" %>
<%@ page import="java.time.format.DateTimeFormatter" %>
<%@ page import="java.util.List" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%
    User currentUser = (User) session.getAttribute("loggedInUser");
    if (currentUser == null) {
        response.sendRedirect(request.getContextPath() + "/login.jsp");
        return;
    }
    ResumeAnalysisDao dao = new ResumeAnalysisDao();
    List<ResumeAnalysis> allAnalyses = dao.findAllByUserId(currentUser.getId());
    int totalScans = allAnalyses.size();
    double avgScore = allAnalyses.stream().mapToInt(ResumeAnalysis::getResumeScore).average().orElse(0.0);
    String latestCategory = totalScans > 0 ? allAnalyses.get(0).getTopCategory() : "No scans yet";
    List<ResumeAnalysis> recentAnalyses = allAnalyses.size() > 5 ? allAnalyses.subList(0, 5) : allAnalyses;
    DateTimeFormatter fmt = DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm");
%>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Dashboard - CareerAI</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.min.css" rel="stylesheet">
    <link href="${pageContext.request.contextPath}/css/styles.css" rel="stylesheet">
</head>
<body>
<%@ include file="/WEB-INF/jspf/navbar.jspf" %>

<div class="container py-4">
    <div class="d-flex flex-wrap justify-content-between align-items-center mb-4">
        <div>
            <h2 class="fw-bold mb-1">Welcome back, <c:out value="${sessionScope.loggedInUser.fullName}"/></h2>
            <p class="text-muted mb-0">Upload any resume format to get AI career matching, skill-gap insights, and scoring.</p>
        </div>
    </div>

    <c:if test="${not empty errorMessage}">
        <div class="alert alert-danger alert-dismissible fade show shadow-sm" role="alert">
            <i class="bi bi-exclamation-octagon-fill me-2"></i>
            <c:out value="${errorMessage}"/>
            <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
        </div>
    </c:if>

    <!-- Stats Summary -->
    <div class="row g-3 mb-4">
        <div class="col-md-4">
            <div class="card stat-card shadow-sm h-100">
                <div class="card-body d-flex align-items-center gap-3">
                    <div class="bg-primary bg-opacity-10 text-primary p-3 rounded-3 fs-4">
                        <i class="bi bi-file-earmark-text"></i>
                    </div>
                    <div>
                        <div class="text-muted small">Total Resumes Analyzed</div>
                        <div class="fs-4 fw-bold"><%= totalScans %></div>
                    </div>
                </div>
            </div>
        </div>
        <div class="col-md-4">
            <div class="card stat-card shadow-sm h-100">
                <div class="card-body d-flex align-items-center gap-3">
                    <div class="bg-success bg-opacity-10 text-success p-3 rounded-3 fs-4">
                        <i class="bi bi-graph-up-arrow"></i>
                    </div>
                    <div>
                        <div class="text-muted small">Average Resume Score</div>
                        <div class="fs-4 fw-bold"><%= String.format("%.0f", avgScore) %> / 100</div>
                    </div>
                </div>
            </div>
        </div>
        <div class="col-md-4">
            <div class="card stat-card shadow-sm h-100">
                <div class="card-body d-flex align-items-center gap-3">
                    <div class="bg-info bg-opacity-10 text-info p-3 rounded-3 fs-4">
                        <i class="bi bi-briefcase"></i>
                    </div>
                    <div>
                        <div class="text-muted small">Latest Top Career Match</div>
                        <div class="fs-5 fw-bold text-truncate" style="max-width: 220px;"><%= latestCategory %></div>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <!-- Universal Upload Zone -->
    <div class="card border-0 shadow-sm rounded-4 mb-4">
        <div class="card-body p-4">
            <h5 class="fw-bold mb-3"><i class="bi bi-cloud-arrow-up me-2 text-primary"></i>Upload Resume for AI Analysis</h5>
            <form id="uploadForm" action="${pageContext.request.contextPath}/upload" method="post" enctype="multipart/form-data">
                <div id="dropZone" class="upload-zone p-5 text-center mb-3">
                    <input type="file" id="resumeFile" name="resumeFile" class="d-none"
                           accept=".pdf,.doc,.docx,.txt,.rtf,.odt,.html,.htm" required>
                    <div class="display-4 text-primary mb-2"><i class="bi bi-file-earmark-arrow-up"></i></div>
                    <h6 class="fw-bold mb-1">Drag &amp; drop your resume here, or click to browse</h6>
                    <p class="text-muted small mb-2">
                        Supports PDF, DOCX, DOC, TXT, RTF, ODT, HTML (Max 15 MB) — powered by Apache Tika
                    </p>
                    <span id="selectedFileName" class="badge bg-secondary d-none px-3 py-2"></span>
                </div>

                <div class="d-flex justify-content-end">
                    <button id="analyzeBtn" type="submit" class="btn btn-primary px-4 py-2 fw-semibold">
                        <span id="btnSpinner" class="spinner-border spinner-border-sm me-2 d-none" role="status"></span>
                        <i id="btnIcon" class="bi bi-stars me-1"></i>
                        <span id="btnText">Analyze Resume</span>
                    </button>
                </div>
            </form>
        </div>
    </div>

    <!-- Recent Analyses -->
    <div class="card border-0 shadow-sm rounded-4">
        <div class="card-header bg-white border-0 pt-4 px-4 d-flex justify-content-between align-items-center">
            <h5 class="fw-bold mb-0"><i class="bi bi-clock-history me-2 text-primary"></i>Recent Analyses</h5>
            <a href="${pageContext.request.contextPath}/history" class="btn btn-sm btn-outline-primary">View All</a>
        </div>
        <div class="card-body p-4">
            <% if (recentAnalyses.isEmpty()) { %>
                <p class="text-muted text-center py-3 mb-0">No resumes analyzed yet. Upload your first resume above!</p>
            <% } else { %>
                <div class="table-responsive">
                    <table class="table table-hover align-middle mb-0">
                        <thead class="table-light">
                        <tr>
                            <th>File Name</th>
                            <th>Top Career Match</th>
                            <th>Confidence</th>
                            <th>Resume Score</th>
                            <th>Analyzed At</th>
                            <th class="text-end">Action</th>
                        </tr>
                        </thead>
                        <tbody>
                        <% for (ResumeAnalysis item : recentAnalyses) { %>
                            <tr>
                                <td class="fw-semibold">
                                    <i class="bi bi-file-earmark-text me-1 text-secondary"></i>
                                    <%= item.getFileName() %>
                                </td>
                                <td><span class="badge bg-primary bg-opacity-10 text-primary"><%= item.getTopCategory() %></span></td>
                                <td><%= String.format("%.1f%%", item.getTopConfidence()) %></td>
                                <td>
                                    <span class="badge <%= item.getResumeScore() >= 75 ? "bg-success" : (item.getResumeScore() >= 50 ? "bg-primary" : "bg-warning text-dark") %>">
                                        <%= item.getResumeScore() %> / 100
                                    </span>
                                </td>
                                <td class="text-muted small"><%= item.getAnalyzedAt().format(fmt) %></td>
                                <td class="text-end">
                                    <a href="${pageContext.request.contextPath}/result.jsp?id=<%= item.getId() %>"
                                       class="btn btn-sm btn-outline-dark">
                                        <i class="bi bi-bar-chart-line me-1"></i>View Report
                                    </a>
                                </td>
                            </tr>
                        <% } %>
                        </tbody>
                    </table>
                </div>
            <% } %>
        </div>
    </div>
</div>

<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js"></script>
<script>
    const dropZone = document.getElementById('dropZone');
    const fileInput = document.getElementById('resumeFile');
    const fileBadge = document.getElementById('selectedFileName');
    const uploadForm = document.getElementById('uploadForm');

    dropZone.addEventListener('click', () => fileInput.click());

    fileInput.addEventListener('change', () => {
        if (fileInput.files.length > 0) {
            fileBadge.textContent = fileInput.files[0].name;
            fileBadge.classList.remove('d-none');
        }
    });

    dropZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        dropZone.classList.add('dragover');
    });

    dropZone.addEventListener('dragleave', () => {
        dropZone.classList.remove('dragover');
    });

    dropZone.addEventListener('drop', (e) => {
        e.preventDefault();
        dropZone.classList.remove('dragover');
        if (e.dataTransfer.files.length > 0) {
            fileInput.files = e.dataTransfer.files;
            fileBadge.textContent = e.dataTransfer.files[0].name;
            fileBadge.classList.remove('d-none');
        }
    });

    uploadForm.addEventListener('submit', () => {
        document.getElementById('analyzeBtn').disabled = true;
        document.getElementById('btnSpinner').classList.remove('d-none');
        document.getElementById('btnIcon').classList.add('d-none');
        document.getElementById('btnText').textContent = 'Analyzing with AI...';
    });
</script>
</body>
</html>
