package com.career.servlet;

import com.career.dao.ResumeAnalysisDao;
import com.career.dao.UserDao;
import com.career.model.ResumeAnalysis;
import com.career.model.User;
import com.career.service.MlApiClientService;
import com.career.service.TikaParserService;
import com.google.gson.Gson;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.MultipartConfig;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.*;

import java.io.IOException;
import java.io.InputStream;
import java.nio.file.Paths;

@WebServlet("/upload")
@MultipartConfig(
        fileSizeThreshold = 1024 * 1024,      // 1 MB
        maxFileSize = 15 * 1024 * 1024,       // 15 MB
        maxRequestSize = 20 * 1024 * 1024     // 20 MB
)
public class UploadAnalyzeServlet extends HttpServlet {

    private final TikaParserService tikaParserService = new TikaParserService();
    private final MlApiClientService mlApiClientService = new MlApiClientService();
    private final ResumeAnalysisDao analysisDao = new ResumeAnalysisDao();
    private final UserDao userDao = new UserDao();
    private final Gson gson = new Gson();

    @Override
    protected void doPost(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {

        HttpSession session = request.getSession(false);
        User sessionUser = (session != null) ? (User) session.getAttribute("loggedInUser") : null;
        if (sessionUser == null) {
            response.sendRedirect(request.getContextPath() + "/login.jsp");
            return;
        }

        Part filePart;
        try {
            filePart = request.getPart("resumeFile");
        } catch (Exception e) {
            forwardError(request, response, "File upload failed or exceeded the 15 MB limit: " + e.getMessage());
            return;
        }

        if (filePart == null || filePart.getSize() == 0) {
            forwardError(request, response, "Please select a resume file to upload.");
            return;
        }

        String submittedName = filePart.getSubmittedFileName();
        String fileName = (submittedName != null && !submittedName.isBlank())
                ? Paths.get(submittedName).getFileName().toString()
                : "uploaded_resume";

        try (InputStream inputStream = filePart.getInputStream()) {
            TikaParserService.ParsedDocument parsedDoc = tikaParserService.extractText(inputStream, fileName);
            MlApiClientService.MlAnalysisResponse mlResult =
                    mlApiClientService.analyzeResume(parsedDoc.getText(), fileName);

            User managedUser = userDao.findById(sessionUser.getId())
                    .orElseThrow(() -> new IllegalStateException("Authenticated user not found."));

            MlApiClientService.CareerPrediction topCareer = mlResult.getTopCareers().get(0);

            ResumeAnalysis analysis = new ResumeAnalysis();
            analysis.setUser(managedUser);
            analysis.setFileName(fileName);
            analysis.setFileType(parsedDoc.getContentType());
            analysis.setExtractedText(parsedDoc.getText());
            analysis.setTopCategory(topCareer.getCategory());
            analysis.setTopConfidence(topCareer.getConfidence());
            analysis.setPredictionsJson(gson.toJson(mlResult.getTopCareers()));
            analysis.setExtractedSkillsJson(gson.toJson(mlResult.getExtractedSkills()));
            analysis.setMissingSkillsJson(gson.toJson(mlResult.getMissingSkills()));
            analysis.setResumeScore(mlResult.getResumeScore());
            analysis.setSuggestionsJson(gson.toJson(mlResult.getSuggestions()));

            ResumeAnalysis saved = analysisDao.save(analysis);
            response.sendRedirect(request.getContextPath() + "/result.jsp?id=" + saved.getId());

        } catch (IllegalArgumentException e) {
            forwardError(request, response, e.getMessage());
        } catch (MlApiClientService.MlServiceException e) {
            forwardError(request, response, e.getMessage());
        } catch (Exception e) {
            forwardError(request, response, "An unexpected error occurred while analyzing the resume: " + e.getMessage());
        }
    }

    private void forwardError(HttpServletRequest request, HttpServletResponse response, String errorMessage)
            throws ServletException, IOException {
        request.setAttribute("errorMessage", errorMessage);
        request.getRequestDispatcher("/dashboard.jsp").forward(request, response);
    }
}
