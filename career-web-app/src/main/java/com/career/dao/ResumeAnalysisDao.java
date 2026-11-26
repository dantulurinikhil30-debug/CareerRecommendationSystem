package com.career.dao;

import com.career.model.ResumeAnalysis;
import com.career.util.HibernateUtil;
import org.hibernate.Session;
import org.hibernate.Transaction;

import java.util.List;
import java.util.Optional;

public class ResumeAnalysisDao {

    public ResumeAnalysis save(ResumeAnalysis analysis) {
        Transaction tx = null;
        try (Session session = HibernateUtil.getSessionFactory().openSession()) {
            tx = session.beginTransaction();
            session.persist(analysis);
            tx.commit();
            return analysis;
        } catch (Exception e) {
            if (tx != null && tx.isActive()) {
                tx.rollback();
            }
            throw e;
        }
    }

    public Optional<ResumeAnalysis> findByIdAndUserId(Long analysisId, Long userId) {
        try (Session session = HibernateUtil.getSessionFactory().openSession()) {
            ResumeAnalysis analysis = session.createQuery(
                            "FROM ResumeAnalysis ra WHERE ra.id = :id AND ra.user.id = :userId",
                            ResumeAnalysis.class)
                    .setParameter("id", analysisId)
                    .setParameter("userId", userId)
                    .uniqueResult();
            return Optional.ofNullable(analysis);
        }
    }

    public List<ResumeAnalysis> findAllByUserId(Long userId) {
        try (Session session = HibernateUtil.getSessionFactory().openSession()) {
            return session.createQuery(
                            "FROM ResumeAnalysis ra WHERE ra.user.id = :userId ORDER BY ra.analyzedAt DESC",
                            ResumeAnalysis.class)
                    .setParameter("userId", userId)
                    .getResultList();
        }
    }

    public List<ResumeAnalysis> findRecentByUserId(Long userId, int limit) {
        try (Session session = HibernateUtil.getSessionFactory().openSession()) {
            return session.createQuery(
                            "FROM ResumeAnalysis ra WHERE ra.user.id = :userId ORDER BY ra.analyzedAt DESC",
                            ResumeAnalysis.class)
                    .setParameter("userId", userId)
                    .setMaxResults(limit)
                    .getResultList();
        }
    }

    public boolean deleteByIdAndUserId(Long analysisId, Long userId) {
        Transaction tx = null;
        try (Session session = HibernateUtil.getSessionFactory().openSession()) {
            tx = session.beginTransaction();
            int deleted = session.createMutationQuery(
                            "DELETE FROM ResumeAnalysis ra WHERE ra.id = :id AND ra.user.id = :userId")
                    .setParameter("id", analysisId)
                    .setParameter("userId", userId)
                    .executeUpdate();
            tx.commit();
            return deleted > 0;
        } catch (Exception e) {
            if (tx != null && tx.isActive()) {
                tx.rollback();
            }
            throw e;
        }
    }
}
