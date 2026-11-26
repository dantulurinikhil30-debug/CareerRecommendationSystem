package com.career.servlet;

import com.career.dao.UserDao;
import com.career.model.User;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.servlet.http.HttpSession;
import org.mindrot.jbcrypt.BCrypt;

import java.io.IOException;
import java.util.regex.Pattern;

@WebServlet("/register")
public class RegisterServlet extends HttpServlet {

    private static final Pattern EMAIL_PATTERN =
            Pattern.compile("^[A-Za-z0-9+_.-]+@[A-Za-z0-9.-]+\\.[A-Za-z]{2,}$");

    private final UserDao userDao = new UserDao();

    @Override
    protected void doGet(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {
        request.getRequestDispatcher("/register.jsp").forward(request, response);
    }

    @Override
    protected void doPost(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {

        String fullName = trimOrEmpty(request.getParameter("fullName"));
        String email = trimOrEmpty(request.getParameter("email")).toLowerCase();
        String password = request.getParameter("password");
        String confirmPassword = request.getParameter("confirmPassword");

        if (fullName.length() < 2) {
            forwardWithError(request, response, "Please enter your full name (at least 2 characters).");
            return;
        }
        if (!EMAIL_PATTERN.matcher(email).matches()) {
            forwardWithError(request, response, "Please enter a valid email address.");
            return;
        }
        if (password == null || password.length() < 6) {
            forwardWithError(request, response, "Password must be at least 6 characters long.");
            return;
        }
        if (!password.equals(confirmPassword)) {
            forwardWithError(request, response, "Passwords do not match.");
            return;
        }

        try {
            if (userDao.findByEmail(email).isPresent()) {
                forwardWithError(request, response, "An account with this email already exists.");
                return;
            }

            String passwordHash = BCrypt.hashpw(password, BCrypt.gensalt(12));
            User user = new User(fullName, email, passwordHash);
            userDao.save(user);

            HttpSession session = request.getSession(true);
            session.setAttribute("loggedInUser", user);

            response.sendRedirect(request.getContextPath() + "/dashboard.jsp");
        } catch (Exception e) {
            forwardWithError(request, response, "Registration failed due to a database error: " + e.getMessage());
        }
    }

    private void forwardWithError(HttpServletRequest request, HttpServletResponse response, String message)
            throws ServletException, IOException {
        request.setAttribute("errorMessage", message);
        request.getRequestDispatcher("/register.jsp").forward(request, response);
    }

    private String trimOrEmpty(String value) {
        return value == null ? "" : value.trim();
    }
}
