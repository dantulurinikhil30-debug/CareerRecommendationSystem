<%@ page contentType="text/html;charset=UTF-8" language="java" %>
<%@ page import="com.career.model.ResumeAnalysis" %>
<%@ page import="java.time.format.DateTimeFormatter" %>
<%@ page import="java.util.List" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%
    List<ResumeAnalysis> analyses = (List<ResumeAnalysis>) request.getAttribute("analyses");
    DateTimeFormatter fmt = DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm");
%>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Analysis History - CareerAI</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.min.css" rel="stylesheet">
    <link href="${pageContext.request.contextPath}/css/styles.css" rel="stylesheet">
</head>
<body>
<%@ include file="/WEB-INF/jspf/navbar.jspf" %>

<div class="container py-4">
    <div class="d-flex flex-wrap justify-content-between align-items-center mb-4 gap-3">
        <div>
            <h2 class="fw-bold mb-1">Resume Analysis History</h2>
            <p class="text-muted mb-0">Review past career predictions or reopen full interactive reports.</p>
        </div>
        <div class="d-flex gap-2">
            <input type="text" id="historySearch" class="form-control" placeholder="Search by file or career...">
            <a href="${pageContext.request.contextPath}/dashboard.jsp" class="btn btn-primary text-nowrap">
                <i class="bi bi-plus-lg me-1"></i>New Scan
            </a>
        </div>
    </div>

    <div class="card border-0 shadow-sm rounded-4">
        <div class="card-body p-4">
            <% if (analyses == null || analyses.isEmpty()) { %>
                <div class="text-center py-5">
                    <i class="bi bi-inbox display-4 text-muted"></i>
                    <p class="text-muted mt-2 mb-3">You haven't analyzed any resumes yet.</p>
                    <a href="${pageContext.request.contextPath}/dashboard.jsp" class="btn btn-primary">Upload Your First Resume</a>
                </div>
            <% } else { %>
                <div class="table-responsive">
                    <table class="table table-hover align-middle mb-0" id="historyTable">
                        <thead class="table-light">
                        <tr>
                            <th>File Name</th>
                            <th>Top Career Match</th>
                            <th>Confidence</th>
                            <th>Score</th>
                            <th>Date</th>
                            <th class="text-end">Actions</th>
                        </tr>
                        </thead>
                        <tbody>
                        <% for (ResumeAnalysis item : analyses) { %>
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
                                    <div class="d-inline-flex gap-2">
                                        <a href="${pageContext.request.contextPath}/result.jsp?id=<%= item.getId() %>"
                                           class="btn btn-sm btn-outline-primary">
                                            <i class="bi bi-bar-chart-line me-1"></i>Report
                                        </a>
                                        <form action="${pageContext.request.contextPath}/analysis/delete" method="post"
                                              onsubmit="return confirm('Delete this analysis record?');">
                                            <input type="hidden" name="id" value="<%= item.getId() %>">
                                            <button type="submit" class="btn btn-sm btn-outline-danger">
                                                <i class="bi bi-trash"></i>
                                            </button>
                                        </form>
                                    </div>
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
    const searchInput = document.getElementById('historySearch');
    const table = document.getElementById('historyTable');
    if (searchInput && table) {
        searchInput.addEventListener('input', () => {
            const q = searchInput.value.toLowerCase();
            const rows = table.querySelectorAll('tbody tr');
            rows.forEach(row => {
                row.style.display = row.textContent.toLowerCase().includes(q) ? '' : 'none';
            });
        });
    }
</script>
</body>
</html>
