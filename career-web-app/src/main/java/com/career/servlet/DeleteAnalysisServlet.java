package com.career.servlet;

import com.career.dao.ResumeAnalysisDao;
import com.career.model.User;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.servlet.http.HttpSession;

import java.io.IOException;

@WebServlet("/analysis/delete")
public class DeleteAnalysisServlet extends HttpServlet {

    private final ResumeAnalysisDao analysisDao = new ResumeAnalysisDao();

    @Override
    protected void doPost(HttpServletRequest request, HttpServletResponse response)
            throws IOException {

        HttpSession session = request.getSession(false);
        User user = (session != null) ? (User) session.getAttribute("loggedInUser") : null;
        if (user == null) {
            response.sendRedirect(request.getContextPath() + "/login.jsp");
            return;
        }

        String idParam = request.getParameter("id");
        if (idParam != null) {
            try {
                Long analysisId = Long.parseLong(idParam.trim());
                analysisDao.deleteByIdAndUserId(analysisId, user.getId());
            } catch (NumberFormatException ignored) {
                // Ignore invalid IDs
            }
        }

        response.sendRedirect(request.getContextPath() + "/history");
    }
}
