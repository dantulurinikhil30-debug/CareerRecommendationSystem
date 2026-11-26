package com.career.servlet;

import com.career.dao.ResumeAnalysisDao;
import com.career.model.ResumeAnalysis;
import com.career.model.User;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.servlet.http.HttpSession;

import java.io.IOException;
import java.util.List;

@WebServlet("/history")
public class HistoryServlet extends HttpServlet {

    private final ResumeAnalysisDao analysisDao = new ResumeAnalysisDao();

    @Override
    protected void doGet(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {

        HttpSession session = request.getSession(false);
        User user = (session != null) ? (User) session.getAttribute("loggedInUser") : null;
        if (user == null) {
            response.sendRedirect(request.getContextPath() + "/login.jsp");
            return;
        }

        List<ResumeAnalysis> analyses = analysisDao.findAllByUserId(user.getId());
        request.setAttribute("analyses", analyses);
        request.getRequestDispatcher("/history.jsp").forward(request, response);
    }
}
