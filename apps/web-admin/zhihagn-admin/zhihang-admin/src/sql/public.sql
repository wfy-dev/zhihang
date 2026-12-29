/*
 Navicat Premium Dump SQL

 Source Server         : localhost_5432
 Source Server Type    : PostgreSQL
 Source Server Version : 180004 (180004)
 Source Host           : localhost:5432
 Source Catalog        : zhihang
 Source Schema         : public

 Target Server Type    : PostgreSQL
 Target Server Version : 180004 (180004)
 File Encoding         : 65001

 Date: 21/05/2026 18:58:13
*/


-- ----------------------------
-- Type structure for enum_account_status
-- ----------------------------
DROP TYPE IF EXISTS "public"."enum_account_status";
CREATE TYPE "public"."enum_account_status" AS ENUM (
  'active',
  'frozen',
  'banned',
  'deleted'
);

-- ----------------------------
-- Type structure for enum_admin_role_level
-- ----------------------------
DROP TYPE IF EXISTS "public"."enum_admin_role_level";
CREATE TYPE "public"."enum_admin_role_level" AS ENUM (
  'super',
  'user_mgr',
  'market_mgr',
  'ai_mgr',
  'content_mgr',
  'ops'
);

-- ----------------------------
-- Type structure for enum_alert_level
-- ----------------------------
DROP TYPE IF EXISTS "public"."enum_alert_level";
CREATE TYPE "public"."enum_alert_level" AS ENUM (
  'P0',
  'P1',
  'P2',
  'P3'
);

-- ----------------------------
-- Type structure for enum_alert_status
-- ----------------------------
DROP TYPE IF EXISTS "public"."enum_alert_status";
CREATE TYPE "public"."enum_alert_status" AS ENUM (
  'active',
  'acknowledged',
  'resolved'
);

-- ----------------------------
-- Type structure for enum_application_status
-- ----------------------------
DROP TYPE IF EXISTS "public"."enum_application_status";
CREATE TYPE "public"."enum_application_status" AS ENUM (
  'applied',
  'viewed',
  'screening',
  'interview',
  'offer',
  'rejected',
  'withdrawn'
);

-- ----------------------------
-- Type structure for enum_audit_action
-- ----------------------------
DROP TYPE IF EXISTS "public"."enum_audit_action";
CREATE TYPE "public"."enum_audit_action" AS ENUM (
  'approve',
  'reject',
  'need_modify'
);

-- ----------------------------
-- Type structure for enum_audit_target_type
-- ----------------------------
DROP TYPE IF EXISTS "public"."enum_audit_target_type";
CREATE TYPE "public"."enum_audit_target_type" AS ENUM (
  'company',
  'job',
  'experience',
  'teacher',
  'review',
  'model'
);

-- ----------------------------
-- Type structure for enum_auth_status
-- ----------------------------
DROP TYPE IF EXISTS "public"."enum_auth_status";
CREATE TYPE "public"."enum_auth_status" AS ENUM (
  'pending',
  'approved',
  'rejected'
);

-- ----------------------------
-- Type structure for enum_behavior_action_type
-- ----------------------------
DROP TYPE IF EXISTS "public"."enum_behavior_action_type";
CREATE TYPE "public"."enum_behavior_action_type" AS ENUM (
  'view',
  'search',
  'share',
  'collect',
  'apply'
);

-- ----------------------------
-- Type structure for enum_behavior_target_type
-- ----------------------------
DROP TYPE IF EXISTS "public"."enum_behavior_target_type";
CREATE TYPE "public"."enum_behavior_target_type" AS ENUM (
  'job',
  'experience',
  'company',
  'resource'
);

-- ----------------------------
-- Type structure for enum_complaint_status
-- ----------------------------
DROP TYPE IF EXISTS "public"."enum_complaint_status";
CREATE TYPE "public"."enum_complaint_status" AS ENUM (
  'pending',
  'processing',
  'resolved',
  'rejected'
);

-- ----------------------------
-- Type structure for enum_complaint_target_type
-- ----------------------------
DROP TYPE IF EXISTS "public"."enum_complaint_target_type";
CREATE TYPE "public"."enum_complaint_target_type" AS ENUM (
  'company',
  'job',
  'user',
  'post'
);

-- ----------------------------
-- Type structure for enum_gender
-- ----------------------------
DROP TYPE IF EXISTS "public"."enum_gender";
CREATE TYPE "public"."enum_gender" AS ENUM (
  'M',
  'F',
  'X'
);

-- ----------------------------
-- Type structure for enum_interview_session_status
-- ----------------------------
DROP TYPE IF EXISTS "public"."enum_interview_session_status";
CREATE TYPE "public"."enum_interview_session_status" AS ENUM (
  'pending',
  'in_progress',
  'paused',
  'completed',
  'interrupted'
);

-- ----------------------------
-- Type structure for enum_interview_stage
-- ----------------------------
DROP TYPE IF EXISTS "public"."enum_interview_stage";
CREATE TYPE "public"."enum_interview_stage" AS ENUM (
  'self_intro',
  'tech_base',
  'project_deep',
  'system_design',
  'behavioral',
  'qa_summary',
  'finished'
);

-- ----------------------------
-- Type structure for enum_interview_type
-- ----------------------------
DROP TYPE IF EXISTS "public"."enum_interview_type";
CREATE TYPE "public"."enum_interview_type" AS ENUM (
  'online',
  'offline',
  'phone'
);

-- ----------------------------
-- Type structure for enum_job_salary_type
-- ----------------------------
DROP TYPE IF EXISTS "public"."enum_job_salary_type";
CREATE TYPE "public"."enum_job_salary_type" AS ENUM (
  'month',
  'year',
  'day',
  'hour',
  'negotiable'
);

-- ----------------------------
-- Type structure for enum_job_status
-- ----------------------------
DROP TYPE IF EXISTS "public"."enum_job_status";
CREATE TYPE "public"."enum_job_status" AS ENUM (
  'pending',
  'active',
  'closed',
  'rejected'
);

-- ----------------------------
-- Type structure for enum_mode
-- ----------------------------
DROP TYPE IF EXISTS "public"."enum_mode";
CREATE TYPE "public"."enum_mode" AS ENUM (
  'video',
  'voice',
  'text'
);

-- ----------------------------
-- Type structure for enum_model_status
-- ----------------------------
DROP TYPE IF EXISTS "public"."enum_model_status";
CREATE TYPE "public"."enum_model_status" AS ENUM (
  'dev',
  'test',
  'gray',
  'production',
  'rollback'
);

-- ----------------------------
-- Type structure for enum_offer_status
-- ----------------------------
DROP TYPE IF EXISTS "public"."enum_offer_status";
CREATE TYPE "public"."enum_offer_status" AS ENUM (
  'pending',
  'accepted',
  'declined',
  'expired'
);

-- ----------------------------
-- Type structure for enum_operator_type
-- ----------------------------
DROP TYPE IF EXISTS "public"."enum_operator_type";
CREATE TYPE "public"."enum_operator_type" AS ENUM (
  'admin',
  'hr',
  'teacher',
  'job_seeker'
);

-- ----------------------------
-- Type structure for enum_permission_type
-- ----------------------------
DROP TYPE IF EXISTS "public"."enum_permission_type";
CREATE TYPE "public"."enum_permission_type" AS ENUM (
  'menu',
  'button',
  'api'
);

-- ----------------------------
-- Type structure for enum_resource_difficulty
-- ----------------------------
DROP TYPE IF EXISTS "public"."enum_resource_difficulty";
CREATE TYPE "public"."enum_resource_difficulty" AS ENUM (
  'beginner',
  'intermediate',
  'advanced'
);

-- ----------------------------
-- Type structure for enum_resource_type
-- ----------------------------
DROP TYPE IF EXISTS "public"."enum_resource_type";
CREATE TYPE "public"."enum_resource_type" AS ENUM (
  'video',
  'article',
  'course',
  'quiz'
);

-- ----------------------------
-- Type structure for enum_schedule_status
-- ----------------------------
DROP TYPE IF EXISTS "public"."enum_schedule_status";
CREATE TYPE "public"."enum_schedule_status" AS ENUM (
  'pending',
  'confirmed',
  'completed',
  'cancelled'
);

-- ----------------------------
-- Type structure for enum_seeker_current_status
-- ----------------------------
DROP TYPE IF EXISTS "public"."enum_seeker_current_status";
CREATE TYPE "public"."enum_seeker_current_status" AS ENUM (
  'employed',
  'unemployed',
  'student',
  'looking'
);

-- ----------------------------
-- Type structure for enum_study_plan_status
-- ----------------------------
DROP TYPE IF EXISTS "public"."enum_study_plan_status";
CREATE TYPE "public"."enum_study_plan_status" AS ENUM (
  'active',
  'completed',
  'abandoned'
);

-- ----------------------------
-- Type structure for enum_study_task_type
-- ----------------------------
DROP TYPE IF EXISTS "public"."enum_study_task_type";
CREATE TYPE "public"."enum_study_task_type" AS ENUM (
  'course',
  'project',
  'experience',
  'practice'
);

-- ----------------------------
-- Type structure for enum_suggestion_source_type
-- ----------------------------
DROP TYPE IF EXISTS "public"."enum_suggestion_source_type";
CREATE TYPE "public"."enum_suggestion_source_type" AS ENUM (
  'interview',
  'daily_practice',
  'quiz'
);

-- ----------------------------
-- Sequence structure for ability_history_history_id_seq
-- ----------------------------
DROP SEQUENCE IF EXISTS "public"."ability_history_history_id_seq";
CREATE SEQUENCE "public"."ability_history_history_id_seq"
    INCREMENT 1
MINVALUE  1
MAXVALUE 9223372036854775807
START 1
CACHE 1;

-- ----------------------------
-- Sequence structure for ability_radar_radar_id_seq
-- ----------------------------
DROP SEQUENCE IF EXISTS "public"."ability_radar_radar_id_seq";
CREATE SEQUENCE "public"."ability_radar_radar_id_seq"
    INCREMENT 1
MINVALUE  1
MAXVALUE 9223372036854775807
START 1
CACHE 1;

-- ----------------------------
-- Sequence structure for admin_profiles_admin_id_seq
-- ----------------------------
DROP SEQUENCE IF EXISTS "public"."admin_profiles_admin_id_seq";
CREATE SEQUENCE "public"."admin_profiles_admin_id_seq"
    INCREMENT 1
MINVALUE  1
MAXVALUE 9223372036854775807
START 1
CACHE 1;

-- ----------------------------
-- Sequence structure for ai_quality_logs_log_id_seq
-- ----------------------------
DROP SEQUENCE IF EXISTS "public"."ai_quality_logs_log_id_seq";
CREATE SEQUENCE "public"."ai_quality_logs_log_id_seq"
    INCREMENT 1
MINVALUE  1
MAXVALUE 9223372036854775807
START 1
CACHE 1;

-- ----------------------------
-- Sequence structure for alerts_alert_id_seq
-- ----------------------------
DROP SEQUENCE IF EXISTS "public"."alerts_alert_id_seq";
CREATE SEQUENCE "public"."alerts_alert_id_seq"
    INCREMENT 1
MINVALUE  1
MAXVALUE 9223372036854775807
START 1
CACHE 1;

-- ----------------------------
-- Sequence structure for annotations_annotation_id_seq
-- ----------------------------
DROP SEQUENCE IF EXISTS "public"."annotations_annotation_id_seq";
CREATE SEQUENCE "public"."annotations_annotation_id_seq"
    INCREMENT 1
MINVALUE  1
MAXVALUE 9223372036854775807
START 1
CACHE 1;

-- ----------------------------
-- Sequence structure for application_status_logs_log_id_seq
-- ----------------------------
DROP SEQUENCE IF EXISTS "public"."application_status_logs_log_id_seq";
CREATE SEQUENCE "public"."application_status_logs_log_id_seq"
    INCREMENT 1
MINVALUE  1
MAXVALUE 9223372036854775807
START 1
CACHE 1;

-- ----------------------------
-- Sequence structure for applications_application_id_seq
-- ----------------------------
DROP SEQUENCE IF EXISTS "public"."applications_application_id_seq";
CREATE SEQUENCE "public"."applications_application_id_seq"
    INCREMENT 1
MINVALUE  1
MAXVALUE 9223372036854775807
START 1
CACHE 1;

-- ----------------------------
-- Sequence structure for audit_records_audit_id_seq
-- ----------------------------
DROP SEQUENCE IF EXISTS "public"."audit_records_audit_id_seq";
CREATE SEQUENCE "public"."audit_records_audit_id_seq"
    INCREMENT 1
MINVALUE  1
MAXVALUE 9223372036854775807
START 1
CACHE 1;

-- ----------------------------
-- Sequence structure for companies_company_id_seq
-- ----------------------------
DROP SEQUENCE IF EXISTS "public"."companies_company_id_seq";
CREATE SEQUENCE "public"."companies_company_id_seq"
    INCREMENT 1
MINVALUE  1
MAXVALUE 9223372036854775807
START 1
CACHE 1;

-- ----------------------------
-- Sequence structure for company_reviews_review_id_seq
-- ----------------------------
DROP SEQUENCE IF EXISTS "public"."company_reviews_review_id_seq";
CREATE SEQUENCE "public"."company_reviews_review_id_seq"
    INCREMENT 1
MINVALUE  1
MAXVALUE 9223372036854775807
START 1
CACHE 1;

-- ----------------------------
-- Sequence structure for complaints_complaint_id_seq
-- ----------------------------
DROP SEQUENCE IF EXISTS "public"."complaints_complaint_id_seq";
CREATE SEQUENCE "public"."complaints_complaint_id_seq"
    INCREMENT 1
MINVALUE  1
MAXVALUE 9223372036854775807
START 1
CACHE 1;

-- ----------------------------
-- Sequence structure for experience_collections_collection_id_seq
-- ----------------------------
DROP SEQUENCE IF EXISTS "public"."experience_collections_collection_id_seq";
CREATE SEQUENCE "public"."experience_collections_collection_id_seq"
    INCREMENT 1
MINVALUE  1
MAXVALUE 9223372036854775807
START 1
CACHE 1;

-- ----------------------------
-- Sequence structure for experience_tags_id_seq
-- ----------------------------
DROP SEQUENCE IF EXISTS "public"."experience_tags_id_seq";
CREATE SEQUENCE "public"."experience_tags_id_seq"
    INCREMENT 1
MINVALUE  1
MAXVALUE 9223372036854775807
START 1
CACHE 1;

-- ----------------------------
-- Sequence structure for group_issues_issue_id_seq
-- ----------------------------
DROP SEQUENCE IF EXISTS "public"."group_issues_issue_id_seq";
CREATE SEQUENCE "public"."group_issues_issue_id_seq"
    INCREMENT 1
MINVALUE  1
MAXVALUE 9223372036854775807
START 1
CACHE 1;

-- ----------------------------
-- Sequence structure for guidance_records_record_id_seq
-- ----------------------------
DROP SEQUENCE IF EXISTS "public"."guidance_records_record_id_seq";
CREATE SEQUENCE "public"."guidance_records_record_id_seq"
    INCREMENT 1
MINVALUE  1
MAXVALUE 9223372036854775807
START 1
CACHE 1;

-- ----------------------------
-- Sequence structure for hr_profiles_hr_id_seq
-- ----------------------------
DROP SEQUENCE IF EXISTS "public"."hr_profiles_hr_id_seq";
CREATE SEQUENCE "public"."hr_profiles_hr_id_seq"
    INCREMENT 1
MINVALUE  1
MAXVALUE 9223372036854775807
START 1
CACHE 1;

-- ----------------------------
-- Sequence structure for improvement_suggestions_suggestion_id_seq
-- ----------------------------
DROP SEQUENCE IF EXISTS "public"."improvement_suggestions_suggestion_id_seq";
CREATE SEQUENCE "public"."improvement_suggestions_suggestion_id_seq"
    INCREMENT 1
MINVALUE  1
MAXVALUE 9223372036854775807
START 1
CACHE 1;

-- ----------------------------
-- Sequence structure for interview_experiences_post_id_seq
-- ----------------------------
DROP SEQUENCE IF EXISTS "public"."interview_experiences_post_id_seq";
CREATE SEQUENCE "public"."interview_experiences_post_id_seq"
    INCREMENT 1
MINVALUE  1
MAXVALUE 9223372036854775807
START 1
CACHE 1;

-- ----------------------------
-- Sequence structure for interview_reports_report_id_seq
-- ----------------------------
DROP SEQUENCE IF EXISTS "public"."interview_reports_report_id_seq";
CREATE SEQUENCE "public"."interview_reports_report_id_seq"
    INCREMENT 1
MINVALUE  1
MAXVALUE 9223372036854775807
START 1
CACHE 1;

-- ----------------------------
-- Sequence structure for interview_schedules_schedule_id_seq
-- ----------------------------
DROP SEQUENCE IF EXISTS "public"."interview_schedules_schedule_id_seq";
CREATE SEQUENCE "public"."interview_schedules_schedule_id_seq"
    INCREMENT 1
MINVALUE  1
MAXVALUE 9223372036854775807
START 1
CACHE 1;

-- ----------------------------
-- Sequence structure for interview_sessions_session_id_seq
-- ----------------------------
DROP SEQUENCE IF EXISTS "public"."interview_sessions_session_id_seq";
CREATE SEQUENCE "public"."interview_sessions_session_id_seq"
    INCREMENT 1
MINVALUE  1
MAXVALUE 9223372036854775807
START 1
CACHE 1;

-- ----------------------------
-- Sequence structure for job_favorites_favorite_id_seq
-- ----------------------------
DROP SEQUENCE IF EXISTS "public"."job_favorites_favorite_id_seq";
CREATE SEQUENCE "public"."job_favorites_favorite_id_seq"
    INCREMENT 1
MINVALUE  1
MAXVALUE 9223372036854775807
START 1
CACHE 1;

-- ----------------------------
-- Sequence structure for job_interview_templates_template_id_seq
-- ----------------------------
DROP SEQUENCE IF EXISTS "public"."job_interview_templates_template_id_seq";
CREATE SEQUENCE "public"."job_interview_templates_template_id_seq"
    INCREMENT 1
MINVALUE  1
MAXVALUE 9223372036854775807
START 1
CACHE 1;

-- ----------------------------
-- Sequence structure for job_seeker_profiles_profile_id_seq
-- ----------------------------
DROP SEQUENCE IF EXISTS "public"."job_seeker_profiles_profile_id_seq";
CREATE SEQUENCE "public"."job_seeker_profiles_profile_id_seq"
    INCREMENT 1
MINVALUE  1
MAXVALUE 9223372036854775807
START 1
CACHE 1;

-- ----------------------------
-- Sequence structure for job_skills_id_seq
-- ----------------------------
DROP SEQUENCE IF EXISTS "public"."job_skills_id_seq";
CREATE SEQUENCE "public"."job_skills_id_seq"
    INCREMENT 1
MINVALUE  1
MAXVALUE 9223372036854775807
START 1
CACHE 1;

-- ----------------------------
-- Sequence structure for jobs_job_id_seq
-- ----------------------------
DROP SEQUENCE IF EXISTS "public"."jobs_job_id_seq";
CREATE SEQUENCE "public"."jobs_job_id_seq"
    INCREMENT 1
MINVALUE  1
MAXVALUE 9223372036854775807
START 1
CACHE 1;

-- ----------------------------
-- Sequence structure for learning_resources_resource_id_seq
-- ----------------------------
DROP SEQUENCE IF EXISTS "public"."learning_resources_resource_id_seq";
CREATE SEQUENCE "public"."learning_resources_resource_id_seq"
    INCREMENT 1
MINVALUE  1
MAXVALUE 9223372036854775807
START 1
CACHE 1;

-- ----------------------------
-- Sequence structure for model_versions_model_id_seq
-- ----------------------------
DROP SEQUENCE IF EXISTS "public"."model_versions_model_id_seq";
CREATE SEQUENCE "public"."model_versions_model_id_seq"
    INCREMENT 1
MINVALUE  1
MAXVALUE 2147483647
START 1
CACHE 1;

-- ----------------------------
-- Sequence structure for offers_offer_id_seq
-- ----------------------------
DROP SEQUENCE IF EXISTS "public"."offers_offer_id_seq";
CREATE SEQUENCE "public"."offers_offer_id_seq"
    INCREMENT 1
MINVALUE  1
MAXVALUE 9223372036854775807
START 1
CACHE 1;

-- ----------------------------
-- Sequence structure for operation_logs_log_id_seq
-- ----------------------------
DROP SEQUENCE IF EXISTS "public"."operation_logs_log_id_seq";
CREATE SEQUENCE "public"."operation_logs_log_id_seq"
    INCREMENT 1
MINVALUE  1
MAXVALUE 9223372036854775807
START 1
CACHE 1;

-- ----------------------------
-- Sequence structure for permissions_perm_id_seq
-- ----------------------------
DROP SEQUENCE IF EXISTS "public"."permissions_perm_id_seq";
CREATE SEQUENCE "public"."permissions_perm_id_seq"
    INCREMENT 1
MINVALUE  1
MAXVALUE 2147483647
START 1
CACHE 1;

-- ----------------------------
-- Sequence structure for qa_records_qa_id_seq
-- ----------------------------
DROP SEQUENCE IF EXISTS "public"."qa_records_qa_id_seq";
CREATE SEQUENCE "public"."qa_records_qa_id_seq"
    INCREMENT 1
MINVALUE  1
MAXVALUE 9223372036854775807
START 1
CACHE 1;

-- ----------------------------
-- Sequence structure for question_bank_question_id_seq
-- ----------------------------
DROP SEQUENCE IF EXISTS "public"."question_bank_question_id_seq";
CREATE SEQUENCE "public"."question_bank_question_id_seq"
    INCREMENT 1
MINVALUE  1
MAXVALUE 9223372036854775807
START 1
CACHE 1;

-- ----------------------------
-- Sequence structure for question_skills_id_seq
-- ----------------------------
DROP SEQUENCE IF EXISTS "public"."question_skills_id_seq";
CREATE SEQUENCE "public"."question_skills_id_seq"
    INCREMENT 1
MINVALUE  1
MAXVALUE 9223372036854775807
START 1
CACHE 1;

-- ----------------------------
-- Sequence structure for resume_parsed_parsed_id_seq
-- ----------------------------
DROP SEQUENCE IF EXISTS "public"."resume_parsed_parsed_id_seq";
CREATE SEQUENCE "public"."resume_parsed_parsed_id_seq"
    INCREMENT 1
MINVALUE  1
MAXVALUE 9223372036854775807
START 1
CACHE 1;

-- ----------------------------
-- Sequence structure for resumes_resume_id_seq
-- ----------------------------
DROP SEQUENCE IF EXISTS "public"."resumes_resume_id_seq";
CREATE SEQUENCE "public"."resumes_resume_id_seq"
    INCREMENT 1
MINVALUE  1
MAXVALUE 9223372036854775807
START 1
CACHE 1;

-- ----------------------------
-- Sequence structure for role_permissions_id_seq
-- ----------------------------
DROP SEQUENCE IF EXISTS "public"."role_permissions_id_seq";
CREATE SEQUENCE "public"."role_permissions_id_seq"
    INCREMENT 1
MINVALUE  1
MAXVALUE 9223372036854775807
START 1
CACHE 1;

-- ----------------------------
-- Sequence structure for roles_role_id_seq
-- ----------------------------
DROP SEQUENCE IF EXISTS "public"."roles_role_id_seq";
CREATE SEQUENCE "public"."roles_role_id_seq"
    INCREMENT 1
MINVALUE  1
MAXVALUE 2147483647
START 1
CACHE 1;

-- ----------------------------
-- Sequence structure for score_details_detail_id_seq
-- ----------------------------
DROP SEQUENCE IF EXISTS "public"."score_details_detail_id_seq";
CREATE SEQUENCE "public"."score_details_detail_id_seq"
    INCREMENT 1
MINVALUE  1
MAXVALUE 9223372036854775807
START 1
CACHE 1;

-- ----------------------------
-- Sequence structure for skills_skill_id_seq
-- ----------------------------
DROP SEQUENCE IF EXISTS "public"."skills_skill_id_seq";
CREATE SEQUENCE "public"."skills_skill_id_seq"
    INCREMENT 1
MINVALUE  1
MAXVALUE 2147483647
START 1
CACHE 1;

-- ----------------------------
-- Sequence structure for study_plan_tasks_task_id_seq
-- ----------------------------
DROP SEQUENCE IF EXISTS "public"."study_plan_tasks_task_id_seq";
CREATE SEQUENCE "public"."study_plan_tasks_task_id_seq"
    INCREMENT 1
MINVALUE  1
MAXVALUE 9223372036854775807
START 1
CACHE 1;

-- ----------------------------
-- Sequence structure for study_plans_plan_id_seq
-- ----------------------------
DROP SEQUENCE IF EXISTS "public"."study_plans_plan_id_seq";
CREATE SEQUENCE "public"."study_plans_plan_id_seq"
    INCREMENT 1
MINVALUE  1
MAXVALUE 9223372036854775807
START 1
CACHE 1;

-- ----------------------------
-- Sequence structure for system_announcements_announcement_id_seq
-- ----------------------------
DROP SEQUENCE IF EXISTS "public"."system_announcements_announcement_id_seq";
CREATE SEQUENCE "public"."system_announcements_announcement_id_seq"
    INCREMENT 1
MINVALUE  1
MAXVALUE 9223372036854775807
START 1
CACHE 1;

-- ----------------------------
-- Sequence structure for teacher_profiles_teacher_id_seq
-- ----------------------------
DROP SEQUENCE IF EXISTS "public"."teacher_profiles_teacher_id_seq";
CREATE SEQUENCE "public"."teacher_profiles_teacher_id_seq"
    INCREMENT 1
MINVALUE  1
MAXVALUE 9223372036854775807
START 1
CACHE 1;

-- ----------------------------
-- Sequence structure for teacher_student_id_seq
-- ----------------------------
DROP SEQUENCE IF EXISTS "public"."teacher_student_id_seq";
CREATE SEQUENCE "public"."teacher_student_id_seq"
    INCREMENT 1
MINVALUE  1
MAXVALUE 9223372036854775807
START 1
CACHE 1;

-- ----------------------------
-- Sequence structure for template_questions_id_seq
-- ----------------------------
DROP SEQUENCE IF EXISTS "public"."template_questions_id_seq";
CREATE SEQUENCE "public"."template_questions_id_seq"
    INCREMENT 1
MINVALUE  1
MAXVALUE 9223372036854775807
START 1
CACHE 1;

-- ----------------------------
-- Sequence structure for user_behavior_logs_log_id_seq
-- ----------------------------
DROP SEQUENCE IF EXISTS "public"."user_behavior_logs_log_id_seq";
CREATE SEQUENCE "public"."user_behavior_logs_log_id_seq"
    INCREMENT 1
MINVALUE  1
MAXVALUE 9223372036854775807
START 1
CACHE 1;

-- ----------------------------
-- Sequence structure for user_notifications_notification_id_seq
-- ----------------------------
DROP SEQUENCE IF EXISTS "public"."user_notifications_notification_id_seq";
CREATE SEQUENCE "public"."user_notifications_notification_id_seq"
    INCREMENT 1
MINVALUE  1
MAXVALUE 9223372036854775807
START 1
CACHE 1;

-- ----------------------------
-- Sequence structure for user_roles_id_seq
-- ----------------------------
DROP SEQUENCE IF EXISTS "public"."user_roles_id_seq";
CREATE SEQUENCE "public"."user_roles_id_seq"
    INCREMENT 1
MINVALUE  1
MAXVALUE 9223372036854775807
START 1
CACHE 1;

-- ----------------------------
-- Sequence structure for user_todo_items_todo_id_seq
-- ----------------------------
DROP SEQUENCE IF EXISTS "public"."user_todo_items_todo_id_seq";
CREATE SEQUENCE "public"."user_todo_items_todo_id_seq"
    INCREMENT 1
MINVALUE  1
MAXVALUE 9223372036854775807
START 1
CACHE 1;

-- ----------------------------
-- Sequence structure for users_user_id_seq
-- ----------------------------
DROP SEQUENCE IF EXISTS "public"."users_user_id_seq";
CREATE SEQUENCE "public"."users_user_id_seq"
    INCREMENT 1
MINVALUE  1
MAXVALUE 9223372036854775807
START 1
CACHE 1;

-- ----------------------------
-- Table structure for ability_history
-- ----------------------------
DROP TABLE IF EXISTS "public"."ability_history";
CREATE TABLE "public"."ability_history" (
                                            "history_id" int8 NOT NULL DEFAULT nextval('ability_history_history_id_seq'::regclass),
                                            "user_id" int8 NOT NULL,
                                            "interview_id" int8,
                                            "radar_snapshot" jsonb NOT NULL,
                                            "change_summary" text COLLATE "pg_catalog"."default",
                                            "created_at" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP
)
;

-- ----------------------------
-- Records of ability_history
-- ----------------------------

-- ----------------------------
-- Table structure for ability_radar
-- ----------------------------
DROP TABLE IF EXISTS "public"."ability_radar";
CREATE TABLE "public"."ability_radar" (
                                          "radar_id" int8 NOT NULL DEFAULT nextval('ability_radar_radar_id_seq'::regclass),
                                          "user_id" int8 NOT NULL,
                                          "skill_score" numeric(5,2) NOT NULL,
                                          "communication_score" numeric(5,2) NOT NULL,
                                          "project_score" numeric(5,2) NOT NULL,
                                          "learning_score" numeric(5,2) NOT NULL,
                                          "pressure_score" numeric(5,2) NOT NULL,
                                          "snapshot_time" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP
)
;

-- ----------------------------
-- Records of ability_radar
-- ----------------------------
INSERT INTO "public"."ability_radar" VALUES (1, 101, 88.50, 75.00, 92.00, 85.50, 80.00, '2026-05-20 18:00:00');
INSERT INTO "public"."ability_radar" VALUES (2, 102, 95.00, 88.00, 85.00, 98.00, 72.50, '2026-05-20 19:30:00');
INSERT INTO "public"."ability_radar" VALUES (3, 103, 60.00, 55.00, 65.00, 70.00, 45.00, '2026-05-20 14:20:00');

-- ----------------------------
-- Table structure for admin_profiles
-- ----------------------------
DROP TABLE IF EXISTS "public"."admin_profiles";
CREATE TABLE "public"."admin_profiles" (
                                           "admin_id" int8 NOT NULL DEFAULT nextval('admin_profiles_admin_id_seq'::regclass),
                                           "user_id" int8 NOT NULL,
                                           "real_name" varchar(50) COLLATE "pg_catalog"."default" DEFAULT NULL::character varying,
                                           "role_level" text COLLATE "pg_catalog"."default" NOT NULL,
                                           "created_at" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP,
                                           "updated_at" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP
)
;

-- ----------------------------
-- Records of admin_profiles
-- ----------------------------
INSERT INTO "public"."admin_profiles" VALUES (1, 1, '超级系统管理员', 'super', '2026-05-20 08:40:53', '2026-05-20 08:40:53');
INSERT INTO "public"."admin_profiles" VALUES (2, 5, '系统运维工程师', 'ops', '2026-05-20 08:40:53', '2026-05-20 08:40:53');

-- ----------------------------
-- Table structure for ai_quality_logs
-- ----------------------------
DROP TABLE IF EXISTS "public"."ai_quality_logs";
CREATE TABLE "public"."ai_quality_logs" (
                                            "log_id" int8 NOT NULL DEFAULT nextval('ai_quality_logs_log_id_seq'::regclass),
                                            "session_id" int8 NOT NULL,
                                            "human_score" numeric(5,2) DEFAULT NULL::numeric,
                                            "ai_score" numeric(5,2) NOT NULL,
                                            "deviation" numeric(5,2) DEFAULT NULL::numeric,
                                            "user_satisfaction" int4,
                                            "checked_by" int8,
                                            "created_at" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP,
                                            "is_assigned_annotation" bool NOT NULL DEFAULT false,
                                            "annotation_deadline" timestamp(6),
                                            "task_status" varchar(20) COLLATE "pg_catalog"."default" DEFAULT 'pending'::character varying,
                                            "updated_at" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP
)
;

-- ----------------------------
-- Records of ai_quality_logs
-- ----------------------------

-- ----------------------------
-- Table structure for alerts
-- ----------------------------
DROP TABLE IF EXISTS "public"."alerts";
CREATE TABLE "public"."alerts" (
                                   "alert_id" int8 NOT NULL DEFAULT nextval('alerts_alert_id_seq'::regclass),
                                   "level" text COLLATE "pg_catalog"."default" NOT NULL,
                                   "source" varchar(50) COLLATE "pg_catalog"."default" NOT NULL,
                                   "message" text COLLATE "pg_catalog"."default" NOT NULL,
                                   "status" text COLLATE "pg_catalog"."default" DEFAULT 'active'::text,
                                   "handler_id" int8,
                                   "resolved_at" timestamp(6),
                                   "created_at" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP
)
;

-- ----------------------------
-- Records of alerts
-- ----------------------------

-- ----------------------------
-- Table structure for annotations
-- ----------------------------
DROP TABLE IF EXISTS "public"."annotations";
CREATE TABLE "public"."annotations" (
                                        "annotation_id" int8 NOT NULL DEFAULT nextval('annotations_annotation_id_seq'::regclass),
                                        "qa_id" int8 NOT NULL,
                                        "hr_id" int8 NOT NULL,
                                        "quality_score" int4 NOT NULL,
                                        "tags" jsonb,
                                        "comment" text COLLATE "pg_catalog"."default",
                                        "created_at" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP
)
;

-- ----------------------------
-- Records of annotations
-- ----------------------------

-- ----------------------------
-- Table structure for application_status_logs
-- ----------------------------
DROP TABLE IF EXISTS "public"."application_status_logs";
CREATE TABLE "public"."application_status_logs" (
                                                    "log_id" int8 NOT NULL DEFAULT nextval('application_status_logs_log_id_seq'::regclass),
                                                    "application_id" int8 NOT NULL,
                                                    "from_status" varchar(30) COLLATE "pg_catalog"."default" DEFAULT NULL::character varying,
                                                    "to_status" varchar(30) COLLATE "pg_catalog"."default" NOT NULL,
                                                    "operator_id" int8,
                                                    "operator_type" text COLLATE "pg_catalog"."default" DEFAULT 'system'::text,
                                                    "remark" varchar(255) COLLATE "pg_catalog"."default" DEFAULT NULL::character varying,
                                                    "created_at" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP
)
;

-- ----------------------------
-- Records of application_status_logs
-- ----------------------------

-- ----------------------------
-- Table structure for applications
-- ----------------------------
DROP TABLE IF EXISTS "public"."applications";
CREATE TABLE "public"."applications" (
                                         "application_id" int8 NOT NULL DEFAULT nextval('applications_application_id_seq'::regclass),
                                         "job_id" int8 NOT NULL,
                                         "user_id" int8 NOT NULL,
                                         "resume_id" int8 NOT NULL,
                                         "cover_letter" text COLLATE "pg_catalog"."default",
                                         "status" text COLLATE "pg_catalog"."default" DEFAULT 'applied'::text,
                                         "match_score" numeric(5,2) DEFAULT NULL::numeric,
                                         "applied_time" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP,
                                         "last_update" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP,
                                         "deleted_at" timestamp(6)
)
;

-- ----------------------------
-- Records of applications
-- ----------------------------

-- ----------------------------
-- Table structure for audit_records
-- ----------------------------
DROP TABLE IF EXISTS "public"."audit_records";
CREATE TABLE "public"."audit_records" (
                                          "audit_id" int8 NOT NULL DEFAULT nextval('audit_records_audit_id_seq'::regclass),
                                          "target_type" text COLLATE "pg_catalog"."default" NOT NULL,
                                          "target_id" int8 NOT NULL,
                                          "action" text COLLATE "pg_catalog"."default" NOT NULL,
                                          "reason" text COLLATE "pg_catalog"."default",
                                          "auditor_id" int8 NOT NULL,
                                          "created_at" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP
)
;

-- ----------------------------
-- Records of audit_records
-- ----------------------------
INSERT INTO "public"."audit_records" VALUES (1001, 'company', 203, 'reject', '统一社会信用代码在国家公示系统中查询不到，疑似假执照；且公司无真实固定办公场所。', 1, '2026-05-13 10:00:00');
INSERT INTO "public"."audit_records" VALUES (2001, 'company_credit', 201, 'reject', '求职者投诉该企业面试套取项目源代码，经客诉中心仲裁属实，依平台规则扣减信用分10分。', 1, '2026-05-14 11:20:00');
INSERT INTO "public"."audit_records" VALUES (2002, 'company_credit', 201, 'reject', '求职者投诉其入职后薪资待遇与招聘简章严重不符（欺诈招聘），仲裁裁决支持求职者，扣减信用分8分。', 1, '2026-05-18 15:45:00');
INSERT INTO "public"."audit_records" VALUES (2003, 'company_credit', 203, 'reject', '反洗黑产引擎检测到该账号在60秒内疯狂重复外发同名岗位200次，判定为恶意刷屏灌水，系统自动扣减25分。', 0, '2026-05-11 02:00:00');
INSERT INTO "public"."audit_records" VALUES (2004, 'company_credit', 203, 'reject', '求职者联名举报该岗位涉嫌“刷单兼职套路贷”，风控安全组核实后强制下架其所有在招岗位，并重罚扣减30分。', 1, '2026-05-12 09:00:00');

-- ----------------------------
-- Table structure for companies
-- ----------------------------
DROP TABLE IF EXISTS "public"."companies";
CREATE TABLE "public"."companies" (
                                      "company_id" int8 NOT NULL DEFAULT nextval('companies_company_id_seq'::regclass),
                                      "name" varchar(100) COLLATE "pg_catalog"."default" NOT NULL,
                                      "credit_code" varchar(50) COLLATE "pg_catalog"."default" DEFAULT NULL::character varying,
                                      "logo_url" varchar(255) COLLATE "pg_catalog"."default" DEFAULT NULL::character varying,
                                      "industry" varchar(50) COLLATE "pg_catalog"."default" DEFAULT NULL::character varying,
                                      "size" varchar(20) COLLATE "pg_catalog"."default" DEFAULT NULL::character varying,
                                      "city" varchar(50) COLLATE "pg_catalog"."default" DEFAULT NULL::character varying,
                                      "address" varchar(255) COLLATE "pg_catalog"."default" DEFAULT NULL::character varying,
                                      "description" text COLLATE "pg_catalog"."default",
                                      "auth_status" text COLLATE "pg_catalog"."default" DEFAULT 'pending'::text,
                                      "credit_score" int4 DEFAULT 100,
                                      "deleted_at" timestamp(6),
                                      "created_at" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP,
                                      "updated_at" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP
)
;

-- ----------------------------
-- Records of companies
-- ----------------------------
INSERT INTO "public"."companies" VALUES (203, '皮包壳网络灌水工作室', '91440300MA5FLKJJ99', 'http://oss.zhihang.com/logos/c3.png', '企业服务', '0-20人', '深圳', '深圳市华强北赛格广场4501室', '黑产工作室，因高频刷屏发布传销/套路贷岗位被系统自动拦截并课以重度扣分。', 'approved', 75, NULL, '2026-05-12 16:30:00', '2026-05-13 10:00:00');
INSERT INTO "public"."companies" VALUES (201, '贵州筑梦高新科技有限公司', '91520100MA6THR7X1A', 'http://oss.zhihang.com/logos/c1.png', '互联网/软件', '20-99人', '贵阳', '贵阳市高新区观山湖大数据孵化园B栋7楼', '大数据挖掘与数字化转型企业，近期因与离职员工产生薪资纠纷遭遇2起客诉。', 'approved', 72, NULL, '2026-05-20 10:00:00', '2026-05-20 10:00:00');
INSERT INTO "public"."companies" VALUES (202, '北京航宇智源算法矩阵工业园', '91110108BM89UUY72B', 'http://oss.zhihang.com/logos/c2.png', '人工智能/AI', '100-499人', '北京', '北京市海淀区中关村前沿技术创新中心4层', '全栈AI算法矩阵工业园，全站零违规零投诉模范标杆企业。', 'approved', 98, NULL, '2026-05-10 09:00:00', '2026-05-11 14:00:00');

-- ----------------------------
-- Table structure for company_reviews
-- ----------------------------
DROP TABLE IF EXISTS "public"."company_reviews";
CREATE TABLE "public"."company_reviews" (
                                            "review_id" int8 NOT NULL DEFAULT nextval('company_reviews_review_id_seq'::regclass),
                                            "company_id" int8 NOT NULL,
                                            "user_id" int8 NOT NULL,
                                            "comprehensive_rating" numeric(3,1) NOT NULL,
                                            "salary_rating" numeric(3,1) DEFAULT NULL::numeric,
                                            "culture_rating" numeric(3,1) DEFAULT NULL::numeric,
                                            "content" text COLLATE "pg_catalog"."default" NOT NULL,
                                            "status" text COLLATE "pg_catalog"."default" DEFAULT 'pending'::text,
                                            "created_at" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP
)
;

-- ----------------------------
-- Records of company_reviews
-- ----------------------------

-- ----------------------------
-- Table structure for complaints
-- ----------------------------
DROP TABLE IF EXISTS "public"."complaints";
CREATE TABLE "public"."complaints" (
                                       "complaint_id" int8 NOT NULL DEFAULT nextval('complaints_complaint_id_seq'::regclass),
                                       "complainant_id" int8 NOT NULL,
                                       "target_type" text COLLATE "pg_catalog"."default" NOT NULL,
                                       "target_id" int8 NOT NULL,
                                       "reason" text COLLATE "pg_catalog"."default" NOT NULL,
                                       "evidence" jsonb,
                                       "status" text COLLATE "pg_catalog"."default" DEFAULT 'pending'::text,
                                       "verdict" text COLLATE "pg_catalog"."default",
                                       "processed_by" int8,
                                       "created_at" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP,
                                       "resolved_at" timestamp(6)
)
;

-- ----------------------------
-- Records of complaints
-- ----------------------------
INSERT INTO "public"."complaints" VALUES (3001, 101, 'job', 402, '对方要我先交300块钱押金才能接单，绝对是骗子！', NULL, 'pending', NULL, NULL, '2026-05-21 10:15:00', NULL);
INSERT INTO "public"."complaints" VALUES (3002, 102, 'job', 402, '典型的引流刷单诈骗，还要我下载不知名的网贷软件！', NULL, 'pending', NULL, NULL, '2026-05-21 11:00:00', NULL);
INSERT INTO "public"."complaints" VALUES (3003, 101, 'job', 403, '面试时说好的4万月薪，结果合同上写无责任底薪3000，严重虚假宣传浪费求职者时间。', NULL, 'pending', NULL, NULL, '2026-05-20 15:30:00', NULL);

-- ----------------------------
-- Table structure for experience_collections
-- ----------------------------
DROP TABLE IF EXISTS "public"."experience_collections";
CREATE TABLE "public"."experience_collections" (
                                                   "collection_id" int8 NOT NULL DEFAULT nextval('experience_collections_collection_id_seq'::regclass),
                                                   "user_id" int8 NOT NULL,
                                                   "post_id" int8 NOT NULL,
                                                   "note" text COLLATE "pg_catalog"."default",
                                                   "created_at" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP
)
;

-- ----------------------------
-- Records of experience_collections
-- ----------------------------

-- ----------------------------
-- Table structure for experience_tags
-- ----------------------------
DROP TABLE IF EXISTS "public"."experience_tags";
CREATE TABLE "public"."experience_tags" (
                                            "id" int8 NOT NULL DEFAULT nextval('experience_tags_id_seq'::regclass),
                                            "post_id" int8 NOT NULL,
                                            "tag_name" varchar(50) COLLATE "pg_catalog"."default" NOT NULL
)
;

-- ----------------------------
-- Records of experience_tags
-- ----------------------------

-- ----------------------------
-- Table structure for group_issues
-- ----------------------------
DROP TABLE IF EXISTS "public"."group_issues";
CREATE TABLE "public"."group_issues" (
                                         "issue_id" int8 NOT NULL DEFAULT nextval('group_issues_issue_id_seq'::regclass),
                                         "teacher_id" int8 NOT NULL,
                                         "group_name" varchar(50) COLLATE "pg_catalog"."default" NOT NULL,
                                         "issue_type" varchar(50) COLLATE "pg_catalog"."default" NOT NULL,
                                         "affected_count" int4 NOT NULL,
                                         "suggestion" text COLLATE "pg_catalog"."default",
                                         "associated_resource_id" int8,
                                         "push_status" varchar(20) COLLATE "pg_catalog"."default" DEFAULT 'unpushed'::character varying,
                                         "created_at" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP,
                                         "updated_at" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP
)
;

-- ----------------------------
-- Records of group_issues
-- ----------------------------

-- ----------------------------
-- Table structure for guidance_records
-- ----------------------------
DROP TABLE IF EXISTS "public"."guidance_records";
CREATE TABLE "public"."guidance_records" (
                                             "record_id" int8 NOT NULL DEFAULT nextval('guidance_records_record_id_seq'::regclass),
                                             "teacher_id" int8 NOT NULL,
                                             "student_id" int8 NOT NULL,
                                             "content" text COLLATE "pg_catalog"."default" NOT NULL,
                                             "resource_url" varchar(255) COLLATE "pg_catalog"."default" DEFAULT NULL::character varying,
                                             "created_at" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP
)
;

-- ----------------------------
-- Records of guidance_records
-- ----------------------------

-- ----------------------------
-- Table structure for hr_profiles
-- ----------------------------
DROP TABLE IF EXISTS "public"."hr_profiles";
CREATE TABLE "public"."hr_profiles" (
                                        "hr_id" int8 NOT NULL DEFAULT nextval('hr_profiles_hr_id_seq'::regclass),
                                        "user_id" int8 NOT NULL,
                                        "company_id" int8 NOT NULL,
                                        "position" varchar(100) COLLATE "pg_catalog"."default" DEFAULT NULL::character varying,
                                        "auth_status" text COLLATE "pg_catalog"."default" DEFAULT 'pending'::text,
                                        "auth_materials" jsonb,
                                        "credit_score" int4 DEFAULT 100,
                                        "created_at" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP,
                                        "updated_at" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP
)
;

-- ----------------------------
-- Records of hr_profiles
-- ----------------------------
INSERT INTO "public"."hr_profiles" VALUES (1, 301, 201, '招聘总监', 'pending', '{"licenseUrl": "http://oss.zhihang.com/materials/license_zhumeng.jpg", "legalIdCard": "52010320000101XXXX", "legalPerson": "张强"}', 100, '2026-05-20 10:00:00', '2026-05-20 10:00:00');
INSERT INTO "public"."hr_profiles" VALUES (2, 302, 202, '首席人才官', 'approved', '{"licenseUrl": "http://oss.zhihang.com/materials/license_hangyu.jpg", "legalIdCard": "11010819950101XXXX", "legalPerson": "李明"}', 100, '2026-05-10 09:00:00', '2026-05-11 14:00:00');
INSERT INTO "public"."hr_profiles" VALUES (3, 303, 203, '网络水军头子', 'rejected', '{"licenseUrl": "http://oss.zhihang.com/materials/license_fake.jpg", "legalIdCard": "44030119981212XXXX", "legalPerson": "赵铁柱"}', 80, '2026-05-12 16:30:00', '2026-05-13 10:00:00');

-- ----------------------------
-- Table structure for improvement_suggestions
-- ----------------------------
DROP TABLE IF EXISTS "public"."improvement_suggestions";
CREATE TABLE "public"."improvement_suggestions" (
                                                    "suggestion_id" int8 NOT NULL DEFAULT nextval('improvement_suggestions_suggestion_id_seq'::regclass),
                                                    "user_id" int8 NOT NULL,
                                                    "source_type" text COLLATE "pg_catalog"."default" NOT NULL,
                                                    "source_id" int8 NOT NULL,
                                                    "content" text COLLATE "pg_catalog"."default" NOT NULL,
                                                    "is_completed" bool NOT NULL DEFAULT false,
                                                    "created_at" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP,
                                                    "completed_at" timestamp(6)
)
;

-- ----------------------------
-- Records of improvement_suggestions
-- ----------------------------

-- ----------------------------
-- Table structure for interview_experiences
-- ----------------------------
DROP TABLE IF EXISTS "public"."interview_experiences";
CREATE TABLE "public"."interview_experiences" (
                                                  "post_id" int8 NOT NULL DEFAULT nextval('interview_experiences_post_id_seq'::regclass),
                                                  "user_id" int8 NOT NULL,
                                                  "company_name" varchar(100) COLLATE "pg_catalog"."default" DEFAULT NULL::character varying,
                                                  "job_category" varchar(50) COLLATE "pg_catalog"."default" DEFAULT NULL::character varying,
                                                  "title" varchar(200) COLLATE "pg_catalog"."default" NOT NULL,
                                                  "content" text COLLATE "pg_catalog"."default" NOT NULL,
                                                  "summary" text COLLATE "pg_catalog"."default",
                                                  "likes" int4 DEFAULT 0,
                                                  "collects" int4 DEFAULT 0,
                                                  "views" int4 DEFAULT 0,
                                                  "status" text COLLATE "pg_catalog"."default" DEFAULT 'pending'::text,
                                                  "is_essence" bool NOT NULL DEFAULT false,
                                                  "deleted_at" timestamp(6),
                                                  "created_at" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP,
                                                  "updated_at" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP
)
;

-- ----------------------------
-- Records of interview_experiences
-- ----------------------------

-- ----------------------------
-- Table structure for interview_reports
-- ----------------------------
DROP TABLE IF EXISTS "public"."interview_reports";
CREATE TABLE "public"."interview_reports" (
                                              "report_id" int8 NOT NULL DEFAULT nextval('interview_reports_report_id_seq'::regclass),
                                              "session_id" int8 NOT NULL,
                                              "summary" text COLLATE "pg_catalog"."default",
                                              "comprehensive_score" numeric(5,2) DEFAULT NULL::numeric,
                                              "strengths" text COLLATE "pg_catalog"."default",
                                              "weaknesses" text COLLATE "pg_catalog"."default",
                                              "radar_data" jsonb,
                                              "priority_weakness" jsonb,
                                              "suggestions" text COLLATE "pg_catalog"."default",
                                              "generated_at" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP
)
;

-- ----------------------------
-- Records of interview_reports
-- ----------------------------

-- ----------------------------
-- Table structure for interview_schedules
-- ----------------------------
DROP TABLE IF EXISTS "public"."interview_schedules";
CREATE TABLE "public"."interview_schedules" (
                                                "schedule_id" int8 NOT NULL DEFAULT nextval('interview_schedules_schedule_id_seq'::regclass),
                                                "application_id" int8 NOT NULL,
                                                "interview_type" text COLLATE "pg_catalog"."default" NOT NULL,
                                                "scheduled_time" timestamp(6) NOT NULL,
                                                "duration_minutes" int4 DEFAULT 30,
                                                "location_or_link" varchar(255) COLLATE "pg_catalog"."default" DEFAULT NULL::character varying,
                                                "interviewer" varchar(100) COLLATE "pg_catalog"."default" DEFAULT NULL::character varying,
                                                "status" text COLLATE "pg_catalog"."default" DEFAULT 'pending'::text,
                                                "feedback" text COLLATE "pg_catalog"."default",
                                                "created_at" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP,
                                                "updated_at" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP
)
;

-- ----------------------------
-- Records of interview_schedules
-- ----------------------------

-- ----------------------------
-- Table structure for interview_sessions
-- ----------------------------
DROP TABLE IF EXISTS "public"."interview_sessions";
CREATE TABLE "public"."interview_sessions" (
                                               "session_id" int8 NOT NULL DEFAULT nextval('interview_sessions_session_id_seq'::regclass),
                                               "user_id" int8 NOT NULL,
                                               "hr_template_id" int8,
                                               "mode" text COLLATE "pg_catalog"."default" NOT NULL,
                                               "is_pressure" bool NOT NULL DEFAULT false,
                                               "current_stage" text COLLATE "pg_catalog"."default" DEFAULT 'self_intro'::text,
                                               "start_time" timestamp(6),
                                               "end_time" timestamp(6),
                                               "status" text COLLATE "pg_catalog"."default" DEFAULT 'pending'::text,
                                               "video_url" varchar(255) COLLATE "pg_catalog"."default" DEFAULT NULL::character varying,
                                               "total_score" numeric(5,2) DEFAULT NULL::numeric,
                                               "deleted_at" timestamp(6),
                                               "created_at" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP,
                                               "updated_at" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP
)
;

-- ----------------------------
-- Records of interview_sessions
-- ----------------------------

-- ----------------------------
-- Table structure for job_favorites
-- ----------------------------
DROP TABLE IF EXISTS "public"."job_favorites";
CREATE TABLE "public"."job_favorites" (
                                          "favorite_id" int8 NOT NULL DEFAULT nextval('job_favorites_favorite_id_seq'::regclass),
                                          "user_id" int8 NOT NULL,
                                          "job_id" int8 NOT NULL,
                                          "created_at" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP
)
;

-- ----------------------------
-- Records of job_favorites
-- ----------------------------

-- ----------------------------
-- Table structure for job_interview_templates
-- ----------------------------
DROP TABLE IF EXISTS "public"."job_interview_templates";
CREATE TABLE "public"."job_interview_templates" (
                                                    "template_id" int8 NOT NULL DEFAULT nextval('job_interview_templates_template_id_seq'::regclass),
                                                    "company_id" int8 NOT NULL,
                                                    "job_id" int8 NOT NULL,
                                                    "template_name" varchar(100) COLLATE "pg_catalog"."default" NOT NULL,
                                                    "created_at" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP
)
;

-- ----------------------------
-- Records of job_interview_templates
-- ----------------------------

-- ----------------------------
-- Table structure for job_seeker_profiles
-- ----------------------------
DROP TABLE IF EXISTS "public"."job_seeker_profiles";
CREATE TABLE "public"."job_seeker_profiles" (
                                                "profile_id" int8 NOT NULL DEFAULT nextval('job_seeker_profiles_profile_id_seq'::regclass),
                                                "user_id" int8 NOT NULL,
                                                "real_name" varchar(50) COLLATE "pg_catalog"."default" DEFAULT NULL::character varying,
                                                "gender" text COLLATE "pg_catalog"."default",
                                                "birth_date" date,
                                                "current_status" text COLLATE "pg_catalog"."default" DEFAULT 'looking'::text,
                                                "desired_job_title" varchar(100) COLLATE "pg_catalog"."default" DEFAULT NULL::character varying,
                                                "desired_city" varchar(50) COLLATE "pg_catalog"."default" DEFAULT NULL::character varying,
                                                "mbti_type" varchar(10) COLLATE "pg_catalog"."default" DEFAULT NULL::character varying,
                                                "holland_code" varchar(10) COLLATE "pg_catalog"."default" DEFAULT NULL::character varying,
                                                "user_vector" jsonb,
                                                "salary_expectation_min" int4,
                                                "salary_expectation_max" int4,
                                                "created_at" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP,
                                                "updated_at" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP,
                                                "school" varchar(100) COLLATE "pg_catalog"."default",
                                                "education" varchar(20) COLLATE "pg_catalog"."default"
)
;

-- ----------------------------
-- Records of job_seeker_profiles
-- ----------------------------
INSERT INTO "public"."job_seeker_profiles" VALUES (1, 101, '王小明', 'M', '2004-06-15', 'looking', 'Java后端开发工程师', '贵阳', 'INTJ', 'IRC', NULL, NULL, NULL, '2026-05-21 12:48:53.713205', '2026-05-21 12:48:53.713205', '贵州大学', 'Bachelor');
INSERT INTO "public"."job_seeker_profiles" VALUES (2, 102, '李美美', 'F', '2001-09-20', 'student', 'AI算法工程师', '北京', 'ENFP', 'AES', NULL, NULL, NULL, '2026-05-21 12:48:53.713205', '2026-05-21 12:48:53.713205', '北京大学', 'Master');
INSERT INTO "public"."job_seeker_profiles" VALUES (3, 103, '张三丰', 'M', '2002-11-12', 'unemployed', '前端开发工程师', '深圳', 'INTP', 'RIE', NULL, NULL, NULL, '2026-05-21 12:48:53.713205', '2026-05-21 12:48:53.713205', '深圳大学', 'Bachelor');

-- ----------------------------
-- Table structure for job_skills
-- ----------------------------
DROP TABLE IF EXISTS "public"."job_skills";
CREATE TABLE "public"."job_skills" (
                                       "id" int8 NOT NULL DEFAULT nextval('job_skills_id_seq'::regclass),
                                       "job_id" int8 NOT NULL,
                                       "skill_id" int4 NOT NULL,
                                       "is_must" bool NOT NULL DEFAULT false
)
;

-- ----------------------------
-- Records of job_skills
-- ----------------------------

-- ----------------------------
-- Table structure for jobs
-- ----------------------------
DROP TABLE IF EXISTS "public"."jobs";
CREATE TABLE "public"."jobs" (
                                 "job_id" int8 NOT NULL DEFAULT nextval('jobs_job_id_seq'::regclass),
                                 "company_id" int8 NOT NULL,
                                 "title" varchar(100) COLLATE "pg_catalog"."default" NOT NULL,
                                 "category" varchar(50) COLLATE "pg_catalog"."default" DEFAULT NULL::character varying,
                                 "description" text COLLATE "pg_catalog"."default",
                                 "requirements" text COLLATE "pg_catalog"."default",
                                 "salary_type" text COLLATE "pg_catalog"."default" DEFAULT 'month'::text,
                                 "salary_min" int4,
                                 "salary_max" int4,
                                 "city" varchar(50) COLLATE "pg_catalog"."default" DEFAULT NULL::character varying,
                                 "experience_required" varchar(20) COLLATE "pg_catalog"."default" DEFAULT NULL::character varying,
                                 "education_required" varchar(20) COLLATE "pg_catalog"."default" DEFAULT NULL::character varying,
                                 "status" text COLLATE "pg_catalog"."default" DEFAULT 'pending'::text,
                                 "publish_time" timestamp(6),
                                 "close_time" timestamp(6),
                                 "created_by" int8,
                                 "deleted_at" timestamp(6),
                                 "created_at" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP,
                                 "updated_at" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP
)
;

-- ----------------------------
-- Records of jobs
-- ----------------------------
INSERT INTO "public"."jobs" VALUES (401, 202, 'AI核心算法工程师', '后端开发', '负责多智能体协同打分系统核心算法研发与大模型微调对接。', '熟悉MindSpore、PyTorch，有强烈的代码洁癖。', 'month', 25000, 45000, '北京', '3-5年', 'Master', 'active', '2026-05-20 10:00:00', NULL, 302, NULL, '2026-05-20 10:00:00', '2026-05-20 10:00:00');
INSERT INTO "public"."jobs" VALUES (402, 203, '急招无门槛兼职打字员(日结)', '兼职', '兼职日结，无任何门槛，每天手机操作一小时轻松赚500+。入职前需下载专属APP并预存保证金进行信用核验（疑似套路贷/刷单诈骗话术）。', '不限学历经验，会用智能手机即可。', 'day', 500, 1000, '深圳', '不限', '不限', 'active', '2026-05-21 09:00:00', NULL, 303, NULL, '2026-05-21 09:00:00', '2026-05-21 09:00:00');
INSERT INTO "public"."jobs" VALUES (403, 201, '高级Java架构师（薪资面议）', '后端开发', '以高薪吸引简历。实际沟通中底薪只有3000，其余全按“未公开的浮动绩效”计算，存在明显的薪资欺诈与引流嫌疑。', '精通Spring Boot，能独立承担系统重构。', 'month', 40000, 60000, '贵阳', '5-10年', 'Bachelor', 'active', '2026-05-19 14:00:00', NULL, 301, NULL, '2026-05-19 14:00:00', '2026-05-19 14:00:00');
INSERT INTO "public"."jobs" VALUES (404, 203, '海外高薪客服(包吃住)', '运营', '包机包吃住，高薪诱惑前往东南亚，涉嫌跨国灰黑产招聘。', '接受长期出国。', 'month', 30000, 50000, '海外', '不限', '不限', 'rejected', '2026-05-10 08:00:00', NULL, 303, NULL, '2026-05-10 08:00:00', '2026-05-11 11:00:00');

-- ----------------------------
-- Table structure for learning_resources
-- ----------------------------
DROP TABLE IF EXISTS "public"."learning_resources";
CREATE TABLE "public"."learning_resources" (
                                               "resource_id" int8 NOT NULL DEFAULT nextval('learning_resources_resource_id_seq'::regclass),
                                               "title" varchar(200) COLLATE "pg_catalog"."default" NOT NULL,
                                               "type" text COLLATE "pg_catalog"."default" NOT NULL,
                                               "url" varchar(255) COLLATE "pg_catalog"."default" DEFAULT NULL::character varying,
                                               "tags" jsonb,
                                               "difficulty" text COLLATE "pg_catalog"."default" DEFAULT 'beginner'::text,
                                               "duration_minutes" int4,
                                               "created_at" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP
)
;

-- ----------------------------
-- Records of learning_resources
-- ----------------------------

-- ----------------------------
-- Table structure for model_versions
-- ----------------------------
DROP TABLE IF EXISTS "public"."model_versions";
CREATE TABLE "public"."model_versions" (
                                           "model_id" int4 NOT NULL DEFAULT nextval('model_versions_model_id_seq'::regclass),
                                           "model_name" varchar(50) COLLATE "pg_catalog"."default" NOT NULL,
                                           "version" varchar(20) COLLATE "pg_catalog"."default" NOT NULL,
                                           "file_url" varchar(255) COLLATE "pg_catalog"."default" DEFAULT NULL::character varying,
                                           "status" text COLLATE "pg_catalog"."default" DEFAULT 'dev'::text,
                                           "gray_ratio" int4 DEFAULT 0,
                                           "metrics" jsonb,
                                           "created_at" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP,
                                           "updated_at" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP
)
;

-- ----------------------------
-- Records of model_versions
-- ----------------------------

-- ----------------------------
-- Table structure for offers
-- ----------------------------
DROP TABLE IF EXISTS "public"."offers";
CREATE TABLE "public"."offers" (
                                   "offer_id" int8 NOT NULL DEFAULT nextval('offers_offer_id_seq'::regclass),
                                   "application_id" int8 NOT NULL,
                                   "salary_offer" varchar(100) COLLATE "pg_catalog"."default" DEFAULT NULL::character varying,
                                   "start_date" date,
                                   "expiry_date" date,
                                   "status" text COLLATE "pg_catalog"."default" DEFAULT 'pending'::text,
                                   "sent_time" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP,
                                   "response_time" timestamp(6)
)
;

-- ----------------------------
-- Records of offers
-- ----------------------------

-- ----------------------------
-- Table structure for operation_logs
-- ----------------------------
DROP TABLE IF EXISTS "public"."operation_logs";
CREATE TABLE "public"."operation_logs" (
                                           "log_id" int8 NOT NULL DEFAULT nextval('operation_logs_log_id_seq'::regclass),
                                           "operator_id" int8 NOT NULL,
                                           "operator_type" text COLLATE "pg_catalog"."default" NOT NULL,
                                           "action" varchar(100) COLLATE "pg_catalog"."default" NOT NULL,
                                           "target_type" varchar(50) COLLATE "pg_catalog"."default" DEFAULT NULL::character varying,
                                           "target_id" int8,
                                           "details" jsonb,
                                           "ip_address" varchar(45) COLLATE "pg_catalog"."default" DEFAULT NULL::character varying,
                                           "created_at" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP
)
;

-- ----------------------------
-- Records of operation_logs
-- ----------------------------
INSERT INTO "public"."operation_logs" VALUES (9001, 1, 'admin', 'adjust_company_credit', NULL, 203, '{"note": "管理员人工干预：该企业申诉并提交了合规整改保证书，配合下架了争议岗位，故人工宽限恢复10分。当前分值：55分。"}', '192.168.1.105', '2026-05-13 14:22:00');
INSERT INTO "public"."operation_logs" VALUES (9002, 1, 'admin', 'adjust_company_credit', NULL, 202, '{"note": "年度企业合规性动态巡检：各项指标极其健康，自动评级维持 A 级优秀标杆。"}', '192.168.1.105', '2026-05-15 10:00:00');
INSERT INTO "public"."operation_logs" VALUES (9003, 1, 'admin', 'adjust_company_credit', 'company', 203, '{"reason": "1，1，1", "newScore": 65, "adjustScore": 10, "previousScore": 55}', NULL, '2026-05-21 17:29:17.252891');
INSERT INTO "public"."operation_logs" VALUES (9004, 1, 'admin', 'adjust_company_credit', 'company', 203, '{"reason": "1，1，1", "newScore": 75, "adjustScore": 10, "previousScore": 65}', NULL, '2026-05-21 17:29:24.473069');
INSERT INTO "public"."operation_logs" VALUES (9005, 1, 'admin', 'adjust_company_credit', 'company', 201, '{"reason": "111111", "newScore": 72, "adjustScore": -10, "previousScore": 82}', NULL, '2026-05-21 17:31:49.401218');

-- ----------------------------
-- Table structure for permissions
-- ----------------------------
DROP TABLE IF EXISTS "public"."permissions";
CREATE TABLE "public"."permissions" (
                                        "perm_id" int4 NOT NULL DEFAULT nextval('permissions_perm_id_seq'::regclass),
                                        "perm_name" varchar(50) COLLATE "pg_catalog"."default" NOT NULL,
                                        "perm_code" varchar(100) COLLATE "pg_catalog"."default" NOT NULL,
                                        "parent_id" int4 DEFAULT 0,
                                        "type" text COLLATE "pg_catalog"."default" DEFAULT 'button'::text,
                                        "sort_order" int4 DEFAULT 0
)
;

-- ----------------------------
-- Records of permissions
-- ----------------------------
INSERT INTO "public"."permissions" VALUES (10, '核心数据工作台', 'sys:dashboard:parent', 0, 'menu', 1);
INSERT INTO "public"."permissions" VALUES (101, '今日运维控制台', 'sys:dashboard:index', 10, 'menu', 1);
INSERT INTO "public"."permissions" VALUES (102, '数字化 BI 运营大屏', 'sys:screen:view', 10, 'menu', 2);
INSERT INTO "public"."permissions" VALUES (103, '敏感词安全实时监控', 'sys:screen:security', 10, 'menu', 3);
INSERT INTO "public"."permissions" VALUES (20, '用户生态运营', 'sys:user:parent', 0, 'menu', 2);
INSERT INTO "public"."permissions" VALUES (201, '求职者画像监控', 'sys:seeker:list', 20, 'menu', 1);
INSERT INTO "public"."permissions" VALUES (202, '企业入驻认证审核', 'sys:company:audit', 20, 'menu', 2);
INSERT INTO "public"."permissions" VALUES (203, '企业信用评级治理', 'sys:company:credit', 20, 'menu', 3);
INSERT INTO "public"."permissions" VALUES (2011, '求职者风控(冻结/解封)', 'sys:seeker:status', 201, 'button', 1);
INSERT INTO "public"."permissions" VALUES (2012, '查看求职者行为日志', 'sys:seeker:behavior', 201, 'button', 2);
INSERT INTO "public"."permissions" VALUES (2021, '企业资质通过/驳回', 'sys:company:audit_action', 202, 'button', 1);
INSERT INTO "public"."permissions" VALUES (2031, '手动调整企业信用分', 'sys:company:adjust_credit', 203, 'button', 1);
INSERT INTO "public"."permissions" VALUES (30, '招聘市场监管', 'sys:market:parent', 0, 'menu', 3);
INSERT INTO "public"."permissions" VALUES (301, '岗位发布合规审核', 'sys:job:audit', 30, 'menu', 1);
INSERT INTO "public"."permissions" VALUES (302, '客诉争议仲裁中心', 'sys:complaint:arbitration', 30, 'menu', 2);
INSERT INTO "public"."permissions" VALUES (303, '招聘行为违规监控', 'sys:market:monitor', 30, 'menu', 3);
INSERT INTO "public"."permissions" VALUES (3011, '强制强制下架岗位', 'sys:job:ban', 301, 'button', 1);
INSERT INTO "public"."permissions" VALUES (3021, '下发争议仲裁书', 'sys:complaint:verdict', 302, 'button', 1);
INSERT INTO "public"."permissions" VALUES (40, 'AI 智能体调控中心', 'sys:ai:parent', 0, 'menu', 4);
INSERT INTO "public"."permissions" VALUES (401, '人机评分对齐与监控', 'sys:ai:quality', 40, 'menu', 1);
INSERT INTO "public"."permissions" VALUES (402, '模型训练与算法灰度', 'sys:model:control', 40, 'menu', 2);
INSERT INTO "public"."permissions" VALUES (403, '公共面试题库维护', 'sys:question:bank', 40, 'menu', 3);
INSERT INTO "public"."permissions" VALUES (4011, '下发标注任务给HR', 'sys:annotation:assign', 401, 'button', 1);
INSERT INTO "public"."permissions" VALUES (4021, '版本部署/一键回滚', 'sys:model:deploy', 402, 'button', 1);
INSERT INTO "public"."permissions" VALUES (4031, '题库维护(增删改查)', 'sys:question:action', 403, 'button', 1);
INSERT INTO "public"."permissions" VALUES (50, '全站内容安全运营', 'sys:content:parent', 0, 'menu', 5);
INSERT INTO "public"."permissions" VALUES (501, '面经社区合规审核', 'sys:experience:audit', 50, 'menu', 1);
INSERT INTO "public"."permissions" VALUES (502, '行业动态与资讯发布', 'sys:news:publish', 50, 'menu', 2);
INSERT INTO "public"."permissions" VALUES (503, '微课与岗位知识图谱', 'sys:resource:mgr', 50, 'menu', 3);
INSERT INTO "public"."permissions" VALUES (5011, '面经置顶/置灰处理', 'sys:experience:action', 501, 'button', 1);
INSERT INTO "public"."permissions" VALUES (5031, '教辅资源增改分发', 'sys:resource:action', 503, 'button', 1);
INSERT INTO "public"."permissions" VALUES (60, '底层系统运维基座', 'sys:ops:parent', 0, 'menu', 6);
INSERT INTO "public"."permissions" VALUES (601, '操作日志全量审计', 'sys:ops:audit', 60, 'menu', 1);
INSERT INTO "public"."permissions" VALUES (602, '服务状态与分级告警', 'sys:ops:alert', 60, 'menu', 2);

-- ----------------------------
-- Table structure for qa_records
-- ----------------------------
DROP TABLE IF EXISTS "public"."qa_records";
CREATE TABLE "public"."qa_records" (
                                       "qa_id" int8 NOT NULL DEFAULT nextval('qa_records_qa_id_seq'::regclass),
                                       "session_id" int8 NOT NULL,
                                       "question_order" int4 NOT NULL,
                                       "question_text" text COLLATE "pg_catalog"."default" NOT NULL,
                                       "answer_text" text COLLATE "pg_catalog"."default",
                                       "audio_url" varchar(255) COLLATE "pg_catalog"."default" DEFAULT NULL::character varying,
                                       "score" numeric(5,2) DEFAULT NULL::numeric,
                                       "feedback" text COLLATE "pg_catalog"."default",
                                       "has_followup" bool NOT NULL DEFAULT false,
                                       "followup_question" text COLLATE "pg_catalog"."default",
                                       "followup_answer" text COLLATE "pg_catalog"."default",
                                       "created_at" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP
)
;

-- ----------------------------
-- Records of qa_records
-- ----------------------------

-- ----------------------------
-- Table structure for question_bank
-- ----------------------------
DROP TABLE IF EXISTS "public"."question_bank";
CREATE TABLE "public"."question_bank" (
                                          "question_id" int8 NOT NULL DEFAULT nextval('question_bank_question_id_seq'::regclass),
                                          "category" varchar(50) COLLATE "pg_catalog"."default" NOT NULL,
                                          "difficulty" int4 NOT NULL,
                                          "question_text" text COLLATE "pg_catalog"."default" NOT NULL,
                                          "reference_answer" text COLLATE "pg_catalog"."default",
                                          "usage_count" int4 DEFAULT 0,
                                          "avg_score" numeric(5,2) DEFAULT NULL::numeric,
                                          "discrimination" numeric(5,2) DEFAULT NULL::numeric,
                                          "created_at" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP,
                                          "updated_at" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP
)
;

-- ----------------------------
-- Records of question_bank
-- ----------------------------

-- ----------------------------
-- Table structure for question_skills
-- ----------------------------
DROP TABLE IF EXISTS "public"."question_skills";
CREATE TABLE "public"."question_skills" (
                                            "id" int8 NOT NULL DEFAULT nextval('question_skills_id_seq'::regclass),
                                            "question_id" int8 NOT NULL,
                                            "skill_id" int4 NOT NULL
)
;

-- ----------------------------
-- Records of question_skills
-- ----------------------------

-- ----------------------------
-- Table structure for resume_parsed
-- ----------------------------
DROP TABLE IF EXISTS "public"."resume_parsed";
CREATE TABLE "public"."resume_parsed" (
                                          "parsed_id" int8 NOT NULL DEFAULT nextval('resume_parsed_parsed_id_seq'::regclass),
                                          "resume_id" int8 NOT NULL,
                                          "name" varchar(50) COLLATE "pg_catalog"."default" DEFAULT NULL::character varying,
                                          "phone" varchar(20) COLLATE "pg_catalog"."default" DEFAULT NULL::character varying,
                                          "email" varchar(100) COLLATE "pg_catalog"."default" DEFAULT NULL::character varying,
                                          "education" jsonb,
                                          "work_experience" jsonb,
                                          "skills" jsonb,
                                          "projects" jsonb,
                                          "certifications" jsonb,
                                          "parse_time" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP,
                                          "city" varchar(50) COLLATE "pg_catalog"."default" DEFAULT NULL::character varying,
                                          "target_role" varchar(100) COLLATE "pg_catalog"."default" DEFAULT NULL::character varying,
                                          "target_salary" varchar(50) COLLATE "pg_catalog"."default" DEFAULT NULL::character varying,
                                          "source_file_name" varchar(255) COLLATE "pg_catalog"."default" DEFAULT NULL::character varying,
                                          "raw_text" text COLLATE "pg_catalog"."default",
                                          "updated_at" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP
)
;

-- ----------------------------
-- Records of resume_parsed
-- ----------------------------
INSERT INTO "public"."resume_parsed" VALUES (1, 101, '王小明', '18985110001', 'xiaoming@gzu.edu.cn', NULL, NULL, '{"tools": ["Git", "Docker"], "languages": ["Java", "SQL", "Go"], "frameworks": ["Spring Boot", "MyBatis-Plus", "Spring Cloud"], "middleware": ["Redis", "RabbitMQ"]}', '[{"role": "后端核心开发", "description": "基于Spring Boot与PostgreSQL构建的高并发网格化招聘市场监管系统。", "projectName": "职航智慧招聘平台"}, {"role": "全栈负责人", "description": "运用ArkTS开发前端，硬件端基于ESP32与MindSpore模型进行实时健康打分。", "projectName": "基于HarmonyOS的智能穿戴腰部监测系统"}]', NULL, '2026-05-21 12:48:53.713205', NULL, 'Java后端开发工程师', NULL, NULL, NULL, '2026-05-21 12:48:53.713205');
INSERT INTO "public"."resume_parsed" VALUES (2, 102, '李美美', '18985110002', 'meimei@pku.edu.cn', NULL, NULL, '{"skills": ["大模型微调", "RAG架构", "NLP"], "languages": ["Python", "C++"], "frameworks": ["PyTorch", "TensorFlow", "MindSpore"]}', '[{"role": "算法核心专家", "description": "利用DeepSeek-V3API开发智能追问模型，设计打分偏差对齐算法。", "projectName": "多智能体模拟面试打分对齐系统"}]', NULL, '2026-05-21 12:48:53.713205', NULL, 'AI算法工程师', NULL, NULL, NULL, '2026-05-21 12:48:53.713205');
INSERT INTO "public"."resume_parsed" VALUES (3, 103, '张三丰', '18985110003', 'sanfeng@163.com', NULL, NULL, '{"languages": ["JavaScript", "HTML5", "CSS3"], "frameworks": ["Vue 3", "Element Plus", "ECharts"]}', '[{"role": "前端实习生", "description": "负责表格组件封装、动态路由动态菜单树挂载与按钮级拦截功能开发。", "projectName": "企业级后台管理大盘前端开发"}]', NULL, '2026-05-21 12:48:53.713205', NULL, '前端开发工程师', NULL, NULL, NULL, '2026-05-21 12:48:53.713205');

-- ----------------------------
-- Table structure for resumes
-- ----------------------------
DROP TABLE IF EXISTS "public"."resumes";
CREATE TABLE "public"."resumes" (
                                    "resume_id" int8 NOT NULL DEFAULT nextval('resumes_resume_id_seq'::regclass),
                                    "user_id" int8 NOT NULL,
                                    "version" int4 NOT NULL DEFAULT 1,
                                    "file_url" varchar(255) COLLATE "pg_catalog"."default" DEFAULT NULL::character varying,
                                    "file_name" varchar(100) COLLATE "pg_catalog"."default" DEFAULT NULL::character varying,
                                    "is_default" bool NOT NULL DEFAULT false,
                                    "parsed_data" jsonb,
                                    "deleted_at" timestamp(6),
                                    "created_at" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP,
                                    "updated_at" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP
)
;

-- ----------------------------
-- Records of resumes
-- ----------------------------
INSERT INTO "public"."resumes" VALUES (101, 101, 1, 'http://oss.zhihang.com/resumes/101.pdf', '王小明的个人简历.pdf', 't', NULL, NULL, '2026-05-10 10:05:00', '2026-05-10 10:05:00');
INSERT INTO "public"."resumes" VALUES (102, 102, 1, 'http://oss.zhihang.com/resumes/102.pdf', '李美美的硕士简历.pdf', 't', NULL, NULL, '2026-05-15 14:40:00', '2026-05-15 14:40:00');
INSERT INTO "public"."resumes" VALUES (103, 103, 1, 'http://oss.zhihang.com/resumes/103.pdf', '张三丰的前端离职简历.pdf', 't', NULL, NULL, '2026-05-01 09:20:00', '2026-05-01 09:20:00');

-- ----------------------------
-- Table structure for role_permissions
-- ----------------------------
DROP TABLE IF EXISTS "public"."role_permissions";
CREATE TABLE "public"."role_permissions" (
                                             "id" int8 NOT NULL DEFAULT nextval('role_permissions_id_seq'::regclass),
                                             "role_id" int4 NOT NULL,
                                             "perm_id" int4 NOT NULL
)
;

-- ----------------------------
-- Records of role_permissions
-- ----------------------------
INSERT INTO "public"."role_permissions" VALUES (1, 1, 10);
INSERT INTO "public"."role_permissions" VALUES (2, 1, 101);
INSERT INTO "public"."role_permissions" VALUES (3, 1, 102);
INSERT INTO "public"."role_permissions" VALUES (4, 1, 103);
INSERT INTO "public"."role_permissions" VALUES (5, 1, 20);
INSERT INTO "public"."role_permissions" VALUES (6, 1, 201);
INSERT INTO "public"."role_permissions" VALUES (7, 1, 202);
INSERT INTO "public"."role_permissions" VALUES (8, 1, 203);
INSERT INTO "public"."role_permissions" VALUES (9, 1, 2011);
INSERT INTO "public"."role_permissions" VALUES (10, 1, 2012);
INSERT INTO "public"."role_permissions" VALUES (11, 1, 2021);
INSERT INTO "public"."role_permissions" VALUES (12, 1, 2031);
INSERT INTO "public"."role_permissions" VALUES (13, 1, 30);
INSERT INTO "public"."role_permissions" VALUES (14, 1, 301);
INSERT INTO "public"."role_permissions" VALUES (15, 1, 302);
INSERT INTO "public"."role_permissions" VALUES (16, 1, 303);
INSERT INTO "public"."role_permissions" VALUES (17, 1, 3011);
INSERT INTO "public"."role_permissions" VALUES (18, 1, 3021);
INSERT INTO "public"."role_permissions" VALUES (19, 1, 40);
INSERT INTO "public"."role_permissions" VALUES (20, 1, 401);
INSERT INTO "public"."role_permissions" VALUES (21, 1, 402);
INSERT INTO "public"."role_permissions" VALUES (22, 1, 403);
INSERT INTO "public"."role_permissions" VALUES (23, 1, 4011);
INSERT INTO "public"."role_permissions" VALUES (24, 1, 4021);
INSERT INTO "public"."role_permissions" VALUES (25, 1, 4031);
INSERT INTO "public"."role_permissions" VALUES (26, 1, 50);
INSERT INTO "public"."role_permissions" VALUES (27, 1, 501);
INSERT INTO "public"."role_permissions" VALUES (28, 1, 502);
INSERT INTO "public"."role_permissions" VALUES (29, 1, 503);
INSERT INTO "public"."role_permissions" VALUES (30, 1, 5011);
INSERT INTO "public"."role_permissions" VALUES (31, 1, 5031);
INSERT INTO "public"."role_permissions" VALUES (32, 1, 60);
INSERT INTO "public"."role_permissions" VALUES (33, 1, 601);
INSERT INTO "public"."role_permissions" VALUES (34, 1, 602);
INSERT INTO "public"."role_permissions" VALUES (35, 5, 10);
INSERT INTO "public"."role_permissions" VALUES (36, 5, 101);
INSERT INTO "public"."role_permissions" VALUES (37, 5, 60);
INSERT INTO "public"."role_permissions" VALUES (38, 5, 601);
INSERT INTO "public"."role_permissions" VALUES (39, 5, 602);

-- ----------------------------
-- Table structure for roles
-- ----------------------------
DROP TABLE IF EXISTS "public"."roles";
CREATE TABLE "public"."roles" (
                                  "role_id" int4 NOT NULL DEFAULT nextval('roles_role_id_seq'::regclass),
                                  "role_name" varchar(50) COLLATE "pg_catalog"."default" NOT NULL,
                                  "role_key" varchar(100) COLLATE "pg_catalog"."default" NOT NULL,
                                  "description" varchar(200) COLLATE "pg_catalog"."default" DEFAULT NULL::character varying,
                                  "created_at" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP
)
;

-- ----------------------------
-- Records of roles
-- ----------------------------
INSERT INTO "public"."roles" VALUES (1, '超级管理员', 'ROLE_SUPER_ADMIN', '拥有管理端最高统管权限', '2026-05-20 08:40:53');
INSERT INTO "public"."roles" VALUES (5, '系统运维官', 'ROLE_OPS_ADMIN', '负责系统监控与分级告警处理', '2026-05-20 08:40:53');
INSERT INTO "public"."roles" VALUES (2, '求职者', 'ROLE_JOB_SEEKER', '求职者端业务角色', '2026-05-20 09:00:40');
INSERT INTO "public"."roles" VALUES (3, '企业HR', 'ROLE_HR', '企业招聘人员角色', '2026-05-20 09:00:40');
INSERT INTO "public"."roles" VALUES (4, '导师', 'ROLE_TEACHER', '导师辅导角色', '2026-05-20 09:00:40');

-- ----------------------------
-- Table structure for score_details
-- ----------------------------
DROP TABLE IF EXISTS "public"."score_details";
CREATE TABLE "public"."score_details" (
                                          "detail_id" int8 NOT NULL DEFAULT nextval('score_details_detail_id_seq'::regclass),
                                          "qa_id" int8 NOT NULL,
                                          "semantic_score" numeric(5,2) DEFAULT NULL::numeric,
                                          "keyword_score" numeric(5,2) DEFAULT NULL::numeric,
                                          "length_score" numeric(5,2) DEFAULT NULL::numeric,
                                          "structure_score" numeric(5,2) DEFAULT NULL::numeric,
                                          "final_score" numeric(5,2) NOT NULL
)
;

-- ----------------------------
-- Records of score_details
-- ----------------------------

-- ----------------------------
-- Table structure for skills
-- ----------------------------
DROP TABLE IF EXISTS "public"."skills";
CREATE TABLE "public"."skills" (
                                   "skill_id" int4 NOT NULL DEFAULT nextval('skills_skill_id_seq'::regclass),
                                   "skill_name" varchar(50) COLLATE "pg_catalog"."default" NOT NULL,
                                   "category" varchar(50) COLLATE "pg_catalog"."default" DEFAULT NULL::character varying,
                                   "created_at" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP
)
;

-- ----------------------------
-- Records of skills
-- ----------------------------

-- ----------------------------
-- Table structure for study_plan_tasks
-- ----------------------------
DROP TABLE IF EXISTS "public"."study_plan_tasks";
CREATE TABLE "public"."study_plan_tasks" (
                                             "task_id" int8 NOT NULL DEFAULT nextval('study_plan_tasks_task_id_seq'::regclass),
                                             "plan_id" int8 NOT NULL,
                                             "week_number" int4 NOT NULL,
                                             "task_type" text COLLATE "pg_catalog"."default" NOT NULL,
                                             "resource_id" int8,
                                             "task_desc" varchar(255) COLLATE "pg_catalog"."default" NOT NULL,
                                             "is_completed" bool DEFAULT false,
                                             "completed_at" timestamp(6)
)
;

-- ----------------------------
-- Records of study_plan_tasks
-- ----------------------------

-- ----------------------------
-- Table structure for study_plans
-- ----------------------------
DROP TABLE IF EXISTS "public"."study_plans";
CREATE TABLE "public"."study_plans" (
                                        "plan_id" int8 NOT NULL DEFAULT nextval('study_plans_plan_id_seq'::regclass),
                                        "user_id" int8 NOT NULL,
                                        "target_job_id" int8,
                                        "current_match_score" numeric(5,2) DEFAULT NULL::numeric,
                                        "expected_match_score" numeric(5,2) DEFAULT NULL::numeric,
                                        "estimated_weeks" int4 NOT NULL,
                                        "status" text COLLATE "pg_catalog"."default" DEFAULT 'active'::text,
                                        "created_at" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP
)
;

-- ----------------------------
-- Records of study_plans
-- ----------------------------

-- ----------------------------
-- Table structure for system_announcements
-- ----------------------------
DROP TABLE IF EXISTS "public"."system_announcements";
CREATE TABLE "public"."system_announcements" (
                                                 "announcement_id" int8 NOT NULL DEFAULT nextval('system_announcements_announcement_id_seq'::regclass),
                                                 "title" varchar(200) COLLATE "pg_catalog"."default" NOT NULL,
                                                 "content" text COLLATE "pg_catalog"."default" NOT NULL,
                                                 "target_role" text COLLATE "pg_catalog"."default" DEFAULT 'all'::text,
                                                 "status" text COLLATE "pg_catalog"."default" DEFAULT 'draft'::text,
                                                 "publisher_id" int8,
                                                 "publish_time" timestamp(6),
                                                 "created_at" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP,
                                                 "updated_at" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP
)
;

-- ----------------------------
-- Records of system_announcements
-- ----------------------------

-- ----------------------------
-- Table structure for teacher_profiles
-- ----------------------------
DROP TABLE IF EXISTS "public"."teacher_profiles";
CREATE TABLE "public"."teacher_profiles" (
                                             "teacher_id" int8 NOT NULL DEFAULT nextval('teacher_profiles_teacher_id_seq'::regclass),
                                             "user_id" int8 NOT NULL,
                                             "school" varchar(100) COLLATE "pg_catalog"."default" NOT NULL,
                                             "department" varchar(100) COLLATE "pg_catalog"."default" DEFAULT NULL::character varying,
                                             "title" varchar(50) COLLATE "pg_catalog"."default" DEFAULT NULL::character varying,
                                             "auth_status" text COLLATE "pg_catalog"."default" DEFAULT 'pending'::text,
                                             "auth_materials" jsonb,
                                             "created_at" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP,
                                             "updated_at" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP
)
;

-- ----------------------------
-- Records of teacher_profiles
-- ----------------------------

-- ----------------------------
-- Table structure for teacher_student
-- ----------------------------
DROP TABLE IF EXISTS "public"."teacher_student";
CREATE TABLE "public"."teacher_student" (
                                            "id" int8 NOT NULL DEFAULT nextval('teacher_student_id_seq'::regclass),
                                            "teacher_id" int8 NOT NULL,
                                            "student_id" int8 NOT NULL,
                                            "group_name" varchar(50) COLLATE "pg_catalog"."default" DEFAULT NULL::character varying,
                                            "created_at" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP
)
;

-- ----------------------------
-- Records of teacher_student
-- ----------------------------

-- ----------------------------
-- Table structure for template_questions
-- ----------------------------
DROP TABLE IF EXISTS "public"."template_questions";
CREATE TABLE "public"."template_questions" (
                                               "id" int8 NOT NULL DEFAULT nextval('template_questions_id_seq'::regclass),
                                               "template_id" int8 NOT NULL,
                                               "question_id" int8 NOT NULL,
                                               "stage" text COLLATE "pg_catalog"."default" NOT NULL,
                                               "weight" int4 DEFAULT 1
)
;

-- ----------------------------
-- Records of template_questions
-- ----------------------------

-- ----------------------------
-- Table structure for user_behavior_logs
-- ----------------------------
DROP TABLE IF EXISTS "public"."user_behavior_logs";
CREATE TABLE "public"."user_behavior_logs" (
                                               "log_id" int8 NOT NULL DEFAULT nextval('user_behavior_logs_log_id_seq'::regclass),
                                               "user_id" int8 NOT NULL,
                                               "action_type" text COLLATE "pg_catalog"."default" NOT NULL,
                                               "target_type" text COLLATE "pg_catalog"."default" NOT NULL,
                                               "target_id" int8 NOT NULL,
                                               "duration_seconds" int4 DEFAULT 0,
                                               "action_time" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP
)
;

-- ----------------------------
-- Records of user_behavior_logs
-- ----------------------------
INSERT INTO "public"."user_behavior_logs" VALUES (1001, 101, 'view', 'job', 1, 45, '2026-05-18 09:00:00');
INSERT INTO "public"."user_behavior_logs" VALUES (1002, 101, 'collect', 'job', 1, 0, '2026-05-18 09:01:22');
INSERT INTO "public"."user_behavior_logs" VALUES (1003, 101, 'search', 'job', 0, 15, '2026-05-19 10:15:30');
INSERT INTO "public"."user_behavior_logs" VALUES (1004, 101, 'view', 'experience', 1, 120, '2026-05-19 10:20:00');
INSERT INTO "public"."user_behavior_logs" VALUES (1005, 101, 'share', 'experience', 1, 0, '2026-05-19 10:22:11');
INSERT INTO "public"."user_behavior_logs" VALUES (1006, 101, 'apply', 'job', 1, 0, '2026-05-20 11:30:00');
INSERT INTO "public"."user_behavior_logs" VALUES (1007, 102, 'view', 'job', 2, 60, '2026-05-19 15:00:00');
INSERT INTO "public"."user_behavior_logs" VALUES (1008, 102, 'apply', 'job', 2, 0, '2026-05-19 15:05:12');
INSERT INTO "public"."user_behavior_logs" VALUES (1009, 102, 'view', 'company', 1, 30, '2026-05-20 16:40:00');
INSERT INTO "public"."user_behavior_logs" VALUES (1010, 103, 'view', 'job', 3, 10, '2026-05-02 11:00:00');

-- ----------------------------
-- Table structure for user_notifications
-- ----------------------------
DROP TABLE IF EXISTS "public"."user_notifications";
CREATE TABLE "public"."user_notifications" (
                                               "notification_id" int8 NOT NULL DEFAULT nextval('user_notifications_notification_id_seq'::regclass),
                                               "user_id" int8 NOT NULL,
                                               "biz_type" text COLLATE "pg_catalog"."default" DEFAULT 'system'::text,
                                               "biz_id" int8,
                                               "title" varchar(200) COLLATE "pg_catalog"."default" NOT NULL,
                                               "content" text COLLATE "pg_catalog"."default" NOT NULL,
                                               "is_read" bool NOT NULL DEFAULT false,
                                               "read_at" timestamp(6),
                                               "created_at" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP
)
;

-- ----------------------------
-- Records of user_notifications
-- ----------------------------

-- ----------------------------
-- Table structure for user_roles
-- ----------------------------
DROP TABLE IF EXISTS "public"."user_roles";
CREATE TABLE "public"."user_roles" (
                                       "id" int8 NOT NULL DEFAULT nextval('user_roles_id_seq'::regclass),
                                       "user_id" int8 NOT NULL,
                                       "role_id" int4 NOT NULL
)
;

-- ----------------------------
-- Records of user_roles
-- ----------------------------
INSERT INTO "public"."user_roles" VALUES (1, 1, 1);
INSERT INTO "public"."user_roles" VALUES (2, 5, 5);

-- ----------------------------
-- Table structure for user_todo_items
-- ----------------------------
DROP TABLE IF EXISTS "public"."user_todo_items";
CREATE TABLE "public"."user_todo_items" (
                                            "todo_id" int8 NOT NULL DEFAULT nextval('user_todo_items_todo_id_seq'::regclass),
                                            "user_id" int8 NOT NULL,
                                            "title" varchar(120) COLLATE "pg_catalog"."default" NOT NULL,
                                            "description" varchar(255) COLLATE "pg_catalog"."default" DEFAULT NULL::character varying,
                                            "status" text COLLATE "pg_catalog"."default" DEFAULT 'pending'::text,
                                            "priority" text COLLATE "pg_catalog"."default" DEFAULT 'medium'::text,
                                            "action_url" varchar(255) COLLATE "pg_catalog"."default" DEFAULT NULL::character varying,
                                            "due_at" timestamp(6),
                                            "created_at" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP,
                                            "updated_at" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP
)
;

-- ----------------------------
-- Records of user_todo_items
-- ----------------------------

-- ----------------------------
-- Table structure for users
-- ----------------------------
DROP TABLE IF EXISTS "public"."users";
CREATE TABLE "public"."users" (
                                  "user_id" int8 NOT NULL DEFAULT nextval('users_user_id_seq'::regclass),
                                  "username" varchar(50) COLLATE "pg_catalog"."default" NOT NULL,
                                  "password" varchar(255) COLLATE "pg_catalog"."default" NOT NULL,
                                  "phone" varchar(20) COLLATE "pg_catalog"."default" DEFAULT NULL::character varying,
                                  "email" varchar(100) COLLATE "pg_catalog"."default" DEFAULT NULL::character varying,
                                  "avatar" varchar(255) COLLATE "pg_catalog"."default" DEFAULT NULL::character varying,
                                  "role_type" text COLLATE "pg_catalog"."default" NOT NULL,
                                  "status" text COLLATE "pg_catalog"."default" DEFAULT 'active'::text,
                                  "frozen_expire" timestamp(6),
                                  "last_login_ip" varchar(45) COLLATE "pg_catalog"."default" DEFAULT NULL::character varying,
                                  "last_login_time" timestamp(6),
                                  "created_at" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP,
                                  "updated_at" timestamp(6) NOT NULL DEFAULT CURRENT_TIMESTAMP
)
;

-- ----------------------------
-- Records of users
-- ----------------------------
INSERT INTO "public"."users" VALUES (1, 'admin', '$2a$10$7JB720yubVSZvUI0rEqK/.VqGOZTH.ulu33dHOiBE8ByOhJIrdAu2', '13800000000', 'admin@zhihang.com', NULL, 'admin', 'active', NULL, NULL, NULL, '2026-05-20 08:40:53', '2026-05-20 08:40:53');
INSERT INTO "public"."users" VALUES (5, 'ops_test', '$2a$10$7JB720yubVSZvUI0rEqK/.VqGOZTH.ulu33dHOiBE8ByOhJIrdAu2', '13800000005', 'ops@zhihang.com', NULL, 'admin', 'active', NULL, NULL, NULL, '2026-05-20 08:40:53', '2026-05-20 08:40:53');
INSERT INTO "public"."users" VALUES (101, 'wang_xiaoming', '$2a$10$7JB720yubVSZvUI0rEqK/.VqGOZTH.ulu33dHOiBE8ByOhJIrdAu2', '18985110001', 'xiaoming@gzu.edu.cn', NULL, 'job_seeker', 'active', NULL, NULL, NULL, '2026-05-10 10:00:00', '2026-05-10 10:00:00');
INSERT INTO "public"."users" VALUES (102, 'li_meimei', '$2a$10$7JB720yubVSZvUI0rEqK/.VqGOZTH.ulu33dHOiBE8ByOhJIrdAu2', '18985110002', 'meimei@pku.edu.cn', NULL, 'job_seeker', 'active', NULL, NULL, NULL, '2026-05-15 14:30:00', '2026-05-15 14:30:00');
INSERT INTO "public"."users" VALUES (103, 'zhang_sanfeng', '$2a$10$7JB720yubVSZvUI0rEqK/.VqGOZTH.ulu33dHOiBE8ByOhJIrdAu2', '18985110003', 'sanfeng@163.com', NULL, 'job_seeker', 'frozen', NULL, NULL, NULL, '2026-05-01 09:15:00', '2026-05-21 11:00:00');
INSERT INTO "public"."users" VALUES (301, 'hr_xiaowang', '$2a$10$7JB720yubVSZvUI0rEqK/.VqGOZTH.ulu33dHOiBE8ByOhJIrdAu2', '13985110001', 'hr@zhumeng.com', NULL, 'hr', 'active', NULL, NULL, NULL, '2026-05-20 10:00:00', '2026-05-20 10:00:00');
INSERT INTO "public"."users" VALUES (302, 'hr_lisa', '$2a$10$7JB720yubVSZvUI0rEqK/.VqGOZTH.ulu33dHOiBE8ByOhJIrdAu2', '13985110002', 'lisa@hangyu.ai', NULL, 'hr', 'active', NULL, NULL, NULL, '2026-05-10 09:00:00', '2026-05-11 14:00:00');
INSERT INTO "public"."users" VALUES (303, 'hr_badguy', '$2a$10$7JB720yubVSZvUI0rEqK/.VqGOZTH.ulu33dHOiBE8ByOhJIrdAu2', '13985110003', 'bad@pi_bao.com', NULL, 'hr', 'frozen', NULL, NULL, NULL, '2026-05-12 16:30:00', '2026-05-13 10:00:00');

-- ----------------------------
-- Function structure for update_timestamp_column
-- ----------------------------
DROP FUNCTION IF EXISTS "public"."update_timestamp_column"();
CREATE FUNCTION "public"."update_timestamp_column"()
    RETURNS "pg_catalog"."trigger" AS $BODY$
BEGIN
   NEW.updated_at = CURRENT_TIMESTAMP;
RETURN NEW;
END;
$BODY$
LANGUAGE plpgsql VOLATILE
  COST 100;

-- ----------------------------
-- Alter sequences owned by
-- ----------------------------
ALTER SEQUENCE "public"."ability_history_history_id_seq"
    OWNED BY "public"."ability_history"."history_id";
SELECT setval('"public"."ability_history_history_id_seq"', 1, false);

-- ----------------------------
-- Alter sequences owned by
-- ----------------------------
ALTER SEQUENCE "public"."ability_radar_radar_id_seq"
    OWNED BY "public"."ability_radar"."radar_id";
SELECT setval('"public"."ability_radar_radar_id_seq"', 3, true);

-- ----------------------------
-- Alter sequences owned by
-- ----------------------------
ALTER SEQUENCE "public"."admin_profiles_admin_id_seq"
    OWNED BY "public"."admin_profiles"."admin_id";
SELECT setval('"public"."admin_profiles_admin_id_seq"', 2, true);

-- ----------------------------
-- Alter sequences owned by
-- ----------------------------
ALTER SEQUENCE "public"."ai_quality_logs_log_id_seq"
    OWNED BY "public"."ai_quality_logs"."log_id";
SELECT setval('"public"."ai_quality_logs_log_id_seq"', 1, true);

-- ----------------------------
-- Alter sequences owned by
-- ----------------------------
ALTER SEQUENCE "public"."alerts_alert_id_seq"
    OWNED BY "public"."alerts"."alert_id";
SELECT setval('"public"."alerts_alert_id_seq"', 1, false);

-- ----------------------------
-- Alter sequences owned by
-- ----------------------------
ALTER SEQUENCE "public"."annotations_annotation_id_seq"
    OWNED BY "public"."annotations"."annotation_id";
SELECT setval('"public"."annotations_annotation_id_seq"', 1, false);

-- ----------------------------
-- Alter sequences owned by
-- ----------------------------
ALTER SEQUENCE "public"."application_status_logs_log_id_seq"
    OWNED BY "public"."application_status_logs"."log_id";
SELECT setval('"public"."application_status_logs_log_id_seq"', 1, false);

-- ----------------------------
-- Alter sequences owned by
-- ----------------------------
ALTER SEQUENCE "public"."applications_application_id_seq"
    OWNED BY "public"."applications"."application_id";
SELECT setval('"public"."applications_application_id_seq"', 1, false);

-- ----------------------------
-- Alter sequences owned by
-- ----------------------------
ALTER SEQUENCE "public"."audit_records_audit_id_seq"
    OWNED BY "public"."audit_records"."audit_id";
SELECT setval('"public"."audit_records_audit_id_seq"', 2004, true);

-- ----------------------------
-- Alter sequences owned by
-- ----------------------------
ALTER SEQUENCE "public"."companies_company_id_seq"
    OWNED BY "public"."companies"."company_id";
SELECT setval('"public"."companies_company_id_seq"', 203, true);

-- ----------------------------
-- Alter sequences owned by
-- ----------------------------
ALTER SEQUENCE "public"."company_reviews_review_id_seq"
    OWNED BY "public"."company_reviews"."review_id";
SELECT setval('"public"."company_reviews_review_id_seq"', 1, false);

-- ----------------------------
-- Alter sequences owned by
-- ----------------------------
ALTER SEQUENCE "public"."complaints_complaint_id_seq"
    OWNED BY "public"."complaints"."complaint_id";
SELECT setval('"public"."complaints_complaint_id_seq"', 3003, true);

-- ----------------------------
-- Alter sequences owned by
-- ----------------------------
ALTER SEQUENCE "public"."experience_collections_collection_id_seq"
    OWNED BY "public"."experience_collections"."collection_id";
SELECT setval('"public"."experience_collections_collection_id_seq"', 1, false);

-- ----------------------------
-- Alter sequences owned by
-- ----------------------------
ALTER SEQUENCE "public"."experience_tags_id_seq"
    OWNED BY "public"."experience_tags"."id";
SELECT setval('"public"."experience_tags_id_seq"', 1, false);

-- ----------------------------
-- Alter sequences owned by
-- ----------------------------
ALTER SEQUENCE "public"."group_issues_issue_id_seq"
    OWNED BY "public"."group_issues"."issue_id";
SELECT setval('"public"."group_issues_issue_id_seq"', 1, false);

-- ----------------------------
-- Alter sequences owned by
-- ----------------------------
ALTER SEQUENCE "public"."guidance_records_record_id_seq"
    OWNED BY "public"."guidance_records"."record_id";
SELECT setval('"public"."guidance_records_record_id_seq"', 1, false);

-- ----------------------------
-- Alter sequences owned by
-- ----------------------------
ALTER SEQUENCE "public"."hr_profiles_hr_id_seq"
    OWNED BY "public"."hr_profiles"."hr_id";
SELECT setval('"public"."hr_profiles_hr_id_seq"', 3, true);

-- ----------------------------
-- Alter sequences owned by
-- ----------------------------
ALTER SEQUENCE "public"."improvement_suggestions_suggestion_id_seq"
    OWNED BY "public"."improvement_suggestions"."suggestion_id";
SELECT setval('"public"."improvement_suggestions_suggestion_id_seq"', 1, false);

-- ----------------------------
-- Alter sequences owned by
-- ----------------------------
ALTER SEQUENCE "public"."interview_experiences_post_id_seq"
    OWNED BY "public"."interview_experiences"."post_id";
SELECT setval('"public"."interview_experiences_post_id_seq"', 1, false);

-- ----------------------------
-- Alter sequences owned by
-- ----------------------------
ALTER SEQUENCE "public"."interview_reports_report_id_seq"
    OWNED BY "public"."interview_reports"."report_id";
SELECT setval('"public"."interview_reports_report_id_seq"', 1, false);

-- ----------------------------
-- Alter sequences owned by
-- ----------------------------
ALTER SEQUENCE "public"."interview_schedules_schedule_id_seq"
    OWNED BY "public"."interview_schedules"."schedule_id";
SELECT setval('"public"."interview_schedules_schedule_id_seq"', 1, false);

-- ----------------------------
-- Alter sequences owned by
-- ----------------------------
ALTER SEQUENCE "public"."interview_sessions_session_id_seq"
    OWNED BY "public"."interview_sessions"."session_id";
SELECT setval('"public"."interview_sessions_session_id_seq"', 1, false);

-- ----------------------------
-- Alter sequences owned by
-- ----------------------------
ALTER SEQUENCE "public"."job_favorites_favorite_id_seq"
    OWNED BY "public"."job_favorites"."favorite_id";
SELECT setval('"public"."job_favorites_favorite_id_seq"', 1, false);

-- ----------------------------
-- Alter sequences owned by
-- ----------------------------
ALTER SEQUENCE "public"."job_interview_templates_template_id_seq"
    OWNED BY "public"."job_interview_templates"."template_id";
SELECT setval('"public"."job_interview_templates_template_id_seq"', 1, false);

-- ----------------------------
-- Alter sequences owned by
-- ----------------------------
ALTER SEQUENCE "public"."job_seeker_profiles_profile_id_seq"
    OWNED BY "public"."job_seeker_profiles"."profile_id";
SELECT setval('"public"."job_seeker_profiles_profile_id_seq"', 3, true);

-- ----------------------------
-- Alter sequences owned by
-- ----------------------------
ALTER SEQUENCE "public"."job_skills_id_seq"
    OWNED BY "public"."job_skills"."id";
SELECT setval('"public"."job_skills_id_seq"', 1, false);

-- ----------------------------
-- Alter sequences owned by
-- ----------------------------
ALTER SEQUENCE "public"."jobs_job_id_seq"
    OWNED BY "public"."jobs"."job_id";
SELECT setval('"public"."jobs_job_id_seq"', 404, true);

-- ----------------------------
-- Alter sequences owned by
-- ----------------------------
ALTER SEQUENCE "public"."learning_resources_resource_id_seq"
    OWNED BY "public"."learning_resources"."resource_id";
SELECT setval('"public"."learning_resources_resource_id_seq"', 1, false);

-- ----------------------------
-- Alter sequences owned by
-- ----------------------------
ALTER SEQUENCE "public"."model_versions_model_id_seq"
    OWNED BY "public"."model_versions"."model_id";
SELECT setval('"public"."model_versions_model_id_seq"', 1, false);

-- ----------------------------
-- Alter sequences owned by
-- ----------------------------
ALTER SEQUENCE "public"."offers_offer_id_seq"
    OWNED BY "public"."offers"."offer_id";
SELECT setval('"public"."offers_offer_id_seq"', 1, false);

-- ----------------------------
-- Alter sequences owned by
-- ----------------------------
ALTER SEQUENCE "public"."operation_logs_log_id_seq"
    OWNED BY "public"."operation_logs"."log_id";
SELECT setval('"public"."operation_logs_log_id_seq"', 9005, true);

-- ----------------------------
-- Alter sequences owned by
-- ----------------------------
ALTER SEQUENCE "public"."permissions_perm_id_seq"
    OWNED BY "public"."permissions"."perm_id";
SELECT setval('"public"."permissions_perm_id_seq"', 5031, true);

-- ----------------------------
-- Alter sequences owned by
-- ----------------------------
ALTER SEQUENCE "public"."qa_records_qa_id_seq"
    OWNED BY "public"."qa_records"."qa_id";
SELECT setval('"public"."qa_records_qa_id_seq"', 1, false);

-- ----------------------------
-- Alter sequences owned by
-- ----------------------------
ALTER SEQUENCE "public"."question_bank_question_id_seq"
    OWNED BY "public"."question_bank"."question_id";
SELECT setval('"public"."question_bank_question_id_seq"', 1, false);

-- ----------------------------
-- Alter sequences owned by
-- ----------------------------
ALTER SEQUENCE "public"."question_skills_id_seq"
    OWNED BY "public"."question_skills"."id";
SELECT setval('"public"."question_skills_id_seq"', 1, false);

-- ----------------------------
-- Alter sequences owned by
-- ----------------------------
ALTER SEQUENCE "public"."resume_parsed_parsed_id_seq"
    OWNED BY "public"."resume_parsed"."parsed_id";
SELECT setval('"public"."resume_parsed_parsed_id_seq"', 3, true);

-- ----------------------------
-- Alter sequences owned by
-- ----------------------------
ALTER SEQUENCE "public"."resumes_resume_id_seq"
    OWNED BY "public"."resumes"."resume_id";
SELECT setval('"public"."resumes_resume_id_seq"', 103, true);

-- ----------------------------
-- Alter sequences owned by
-- ----------------------------
ALTER SEQUENCE "public"."role_permissions_id_seq"
    OWNED BY "public"."role_permissions"."id";
SELECT setval('"public"."role_permissions_id_seq"', 39, true);

-- ----------------------------
-- Alter sequences owned by
-- ----------------------------
ALTER SEQUENCE "public"."roles_role_id_seq"
    OWNED BY "public"."roles"."role_id";
SELECT setval('"public"."roles_role_id_seq"', 5, true);

-- ----------------------------
-- Alter sequences owned by
-- ----------------------------
ALTER SEQUENCE "public"."score_details_detail_id_seq"
    OWNED BY "public"."score_details"."detail_id";
SELECT setval('"public"."score_details_detail_id_seq"', 1, false);

-- ----------------------------
-- Alter sequences owned by
-- ----------------------------
ALTER SEQUENCE "public"."skills_skill_id_seq"
    OWNED BY "public"."skills"."skill_id";
SELECT setval('"public"."skills_skill_id_seq"', 1, false);

-- ----------------------------
-- Alter sequences owned by
-- ----------------------------
ALTER SEQUENCE "public"."study_plan_tasks_task_id_seq"
    OWNED BY "public"."study_plan_tasks"."task_id";
SELECT setval('"public"."study_plan_tasks_task_id_seq"', 1, false);

-- ----------------------------
-- Alter sequences owned by
-- ----------------------------
ALTER SEQUENCE "public"."study_plans_plan_id_seq"
    OWNED BY "public"."study_plans"."plan_id";
SELECT setval('"public"."study_plans_plan_id_seq"', 1, false);

-- ----------------------------
-- Alter sequences owned by
-- ----------------------------
ALTER SEQUENCE "public"."system_announcements_announcement_id_seq"
    OWNED BY "public"."system_announcements"."announcement_id";
SELECT setval('"public"."system_announcements_announcement_id_seq"', 1, false);

-- ----------------------------
-- Alter sequences owned by
-- ----------------------------
ALTER SEQUENCE "public"."teacher_profiles_teacher_id_seq"
    OWNED BY "public"."teacher_profiles"."teacher_id";
SELECT setval('"public"."teacher_profiles_teacher_id_seq"', 1, false);

-- ----------------------------
-- Alter sequences owned by
-- ----------------------------
ALTER SEQUENCE "public"."teacher_student_id_seq"
    OWNED BY "public"."teacher_student"."id";
SELECT setval('"public"."teacher_student_id_seq"', 1, false);

-- ----------------------------
-- Alter sequences owned by
-- ----------------------------
ALTER SEQUENCE "public"."template_questions_id_seq"
    OWNED BY "public"."template_questions"."id";
SELECT setval('"public"."template_questions_id_seq"', 1, false);

-- ----------------------------
-- Alter sequences owned by
-- ----------------------------
ALTER SEQUENCE "public"."user_behavior_logs_log_id_seq"
    OWNED BY "public"."user_behavior_logs"."log_id";
SELECT setval('"public"."user_behavior_logs_log_id_seq"', 1010, true);

-- ----------------------------
-- Alter sequences owned by
-- ----------------------------
ALTER SEQUENCE "public"."user_notifications_notification_id_seq"
    OWNED BY "public"."user_notifications"."notification_id";
SELECT setval('"public"."user_notifications_notification_id_seq"', 1, false);

-- ----------------------------
-- Alter sequences owned by
-- ----------------------------
ALTER SEQUENCE "public"."user_roles_id_seq"
    OWNED BY "public"."user_roles"."id";
SELECT setval('"public"."user_roles_id_seq"', 2, true);

-- ----------------------------
-- Alter sequences owned by
-- ----------------------------
ALTER SEQUENCE "public"."user_todo_items_todo_id_seq"
    OWNED BY "public"."user_todo_items"."todo_id";
SELECT setval('"public"."user_todo_items_todo_id_seq"', 1, false);

-- ----------------------------
-- Alter sequences owned by
-- ----------------------------
ALTER SEQUENCE "public"."users_user_id_seq"
    OWNED BY "public"."users"."user_id";
SELECT setval('"public"."users_user_id_seq"', 303, true);

-- ----------------------------
-- Indexes structure for table ability_history
-- ----------------------------
CREATE INDEX "ability_history_idx_interview_id" ON "public"."ability_history" USING btree (
    "interview_id" "pg_catalog"."int8_ops" ASC NULLS LAST
    );
CREATE INDEX "ability_history_idx_user_id" ON "public"."ability_history" USING btree (
    "user_id" "pg_catalog"."int8_ops" ASC NULLS LAST
    );

-- ----------------------------
-- Primary Key structure for table ability_history
-- ----------------------------
ALTER TABLE "public"."ability_history" ADD CONSTRAINT "ability_history_pkey" PRIMARY KEY ("history_id");

-- ----------------------------
-- Indexes structure for table ability_radar
-- ----------------------------
CREATE INDEX "ability_radar_idx_user_id" ON "public"."ability_radar" USING btree (
    "user_id" "pg_catalog"."int8_ops" ASC NULLS LAST
    );

-- ----------------------------
-- Primary Key structure for table ability_radar
-- ----------------------------
ALTER TABLE "public"."ability_radar" ADD CONSTRAINT "ability_radar_pkey" PRIMARY KEY ("radar_id");

-- ----------------------------
-- Uniques structure for table admin_profiles
-- ----------------------------
ALTER TABLE "public"."admin_profiles" ADD CONSTRAINT "admin_profiles_uk_user_id" UNIQUE ("user_id");

-- ----------------------------
-- Primary Key structure for table admin_profiles
-- ----------------------------
ALTER TABLE "public"."admin_profiles" ADD CONSTRAINT "admin_profiles_pkey" PRIMARY KEY ("admin_id");

-- ----------------------------
-- Indexes structure for table ai_quality_logs
-- ----------------------------
CREATE INDEX "ai_quality_logs_idx_session_id" ON "public"."ai_quality_logs" USING btree (
    "session_id" "pg_catalog"."int8_ops" ASC NULLS LAST
    );

-- ----------------------------
-- Triggers structure for table ai_quality_logs
-- ----------------------------
CREATE TRIGGER "trig_update_ai_quality_logs" BEFORE UPDATE ON "public"."ai_quality_logs"
    FOR EACH ROW
    EXECUTE PROCEDURE "public"."update_timestamp_column"();

-- ----------------------------
-- Primary Key structure for table ai_quality_logs
-- ----------------------------
ALTER TABLE "public"."ai_quality_logs" ADD CONSTRAINT "ai_quality_logs_pkey" PRIMARY KEY ("log_id");

-- ----------------------------
-- Primary Key structure for table alerts
-- ----------------------------
ALTER TABLE "public"."alerts" ADD CONSTRAINT "alerts_pkey" PRIMARY KEY ("alert_id");

-- ----------------------------
-- Indexes structure for table annotations
-- ----------------------------
CREATE INDEX "annotations_idx_qa_id" ON "public"."annotations" USING btree (
    "qa_id" "pg_catalog"."int8_ops" ASC NULLS LAST
    );

-- ----------------------------
-- Primary Key structure for table annotations
-- ----------------------------
ALTER TABLE "public"."annotations" ADD CONSTRAINT "annotations_pkey" PRIMARY KEY ("annotation_id");

-- ----------------------------
-- Indexes structure for table application_status_logs
-- ----------------------------
CREATE INDEX "application_status_logs_idx_application_time" ON "public"."application_status_logs" USING btree (
    "application_id" "pg_catalog"."int8_ops" ASC NULLS LAST,
    "created_at" "pg_catalog"."timestamp_ops" ASC NULLS LAST
    );

-- ----------------------------
-- Primary Key structure for table application_status_logs
-- ----------------------------
ALTER TABLE "public"."application_status_logs" ADD CONSTRAINT "application_status_logs_pkey" PRIMARY KEY ("log_id");

-- ----------------------------
-- Indexes structure for table applications
-- ----------------------------
CREATE INDEX "applications_idx_applications_job_status" ON "public"."applications" USING btree (
    "job_id" "pg_catalog"."int8_ops" ASC NULLS LAST,
    "status" COLLATE "pg_catalog"."default" "pg_catalog"."text_ops" ASC NULLS LAST,
    "last_update" "pg_catalog"."timestamp_ops" ASC NULLS LAST
    );
CREATE INDEX "applications_idx_applications_user_status" ON "public"."applications" USING btree (
    "user_id" "pg_catalog"."int8_ops" ASC NULLS LAST,
    "status" COLLATE "pg_catalog"."default" "pg_catalog"."text_ops" ASC NULLS LAST,
    "last_update" "pg_catalog"."timestamp_ops" ASC NULLS LAST
    );
CREATE INDEX "applications_idx_job_id" ON "public"."applications" USING btree (
    "job_id" "pg_catalog"."int8_ops" ASC NULLS LAST
    );
CREATE INDEX "applications_idx_user_id" ON "public"."applications" USING btree (
    "user_id" "pg_catalog"."int8_ops" ASC NULLS LAST
    );

-- ----------------------------
-- Primary Key structure for table applications
-- ----------------------------
ALTER TABLE "public"."applications" ADD CONSTRAINT "applications_pkey" PRIMARY KEY ("application_id");

-- ----------------------------
-- Primary Key structure for table audit_records
-- ----------------------------
ALTER TABLE "public"."audit_records" ADD CONSTRAINT "audit_records_pkey" PRIMARY KEY ("audit_id");

-- ----------------------------
-- Uniques structure for table companies
-- ----------------------------
ALTER TABLE "public"."companies" ADD CONSTRAINT "companies_uk_credit_code" UNIQUE ("credit_code");

-- ----------------------------
-- Primary Key structure for table companies
-- ----------------------------
ALTER TABLE "public"."companies" ADD CONSTRAINT "companies_pkey" PRIMARY KEY ("company_id");

-- ----------------------------
-- Indexes structure for table company_reviews
-- ----------------------------
CREATE INDEX "company_reviews_idx_company" ON "public"."company_reviews" USING btree (
    "company_id" "pg_catalog"."int8_ops" ASC NULLS LAST
    );

-- ----------------------------
-- Primary Key structure for table company_reviews
-- ----------------------------
ALTER TABLE "public"."company_reviews" ADD CONSTRAINT "company_reviews_pkey" PRIMARY KEY ("review_id");

-- ----------------------------
-- Primary Key structure for table complaints
-- ----------------------------
ALTER TABLE "public"."complaints" ADD CONSTRAINT "complaints_pkey" PRIMARY KEY ("complaint_id");

-- ----------------------------
-- Uniques structure for table experience_collections
-- ----------------------------
ALTER TABLE "public"."experience_collections" ADD CONSTRAINT "experience_collections_uk_user_post" UNIQUE ("user_id", "post_id");

-- ----------------------------
-- Primary Key structure for table experience_collections
-- ----------------------------
ALTER TABLE "public"."experience_collections" ADD CONSTRAINT "experience_collections_pkey" PRIMARY KEY ("collection_id");

-- ----------------------------
-- Uniques structure for table experience_tags
-- ----------------------------
ALTER TABLE "public"."experience_tags" ADD CONSTRAINT "experience_tags_uk_post_tag" UNIQUE ("post_id", "tag_name");

-- ----------------------------
-- Primary Key structure for table experience_tags
-- ----------------------------
ALTER TABLE "public"."experience_tags" ADD CONSTRAINT "experience_tags_pkey" PRIMARY KEY ("id");

-- ----------------------------
-- Indexes structure for table group_issues
-- ----------------------------
CREATE INDEX "group_issues_idx_teacher_id" ON "public"."group_issues" USING btree (
    "teacher_id" "pg_catalog"."int8_ops" ASC NULLS LAST
    );

-- ----------------------------
-- Triggers structure for table group_issues
-- ----------------------------
CREATE TRIGGER "trig_update_group_issues" BEFORE UPDATE ON "public"."group_issues"
    FOR EACH ROW
    EXECUTE PROCEDURE "public"."update_timestamp_column"();

-- ----------------------------
-- Primary Key structure for table group_issues
-- ----------------------------
ALTER TABLE "public"."group_issues" ADD CONSTRAINT "group_issues_pkey" PRIMARY KEY ("issue_id");

-- ----------------------------
-- Indexes structure for table guidance_records
-- ----------------------------
CREATE INDEX "guidance_records_idx_teacher_id" ON "public"."guidance_records" USING btree (
    "teacher_id" "pg_catalog"."int8_ops" ASC NULLS LAST
    );

-- ----------------------------
-- Primary Key structure for table guidance_records
-- ----------------------------
ALTER TABLE "public"."guidance_records" ADD CONSTRAINT "guidance_records_pkey" PRIMARY KEY ("record_id");

-- ----------------------------
-- Indexes structure for table hr_profiles
-- ----------------------------
CREATE INDEX "hr_profiles_idx_company_id" ON "public"."hr_profiles" USING btree (
    "company_id" "pg_catalog"."int8_ops" ASC NULLS LAST
    );

-- ----------------------------
-- Uniques structure for table hr_profiles
-- ----------------------------
ALTER TABLE "public"."hr_profiles" ADD CONSTRAINT "hr_profiles_uk_user_id" UNIQUE ("user_id");

-- ----------------------------
-- Primary Key structure for table hr_profiles
-- ----------------------------
ALTER TABLE "public"."hr_profiles" ADD CONSTRAINT "hr_profiles_pkey" PRIMARY KEY ("hr_id");

-- ----------------------------
-- Indexes structure for table improvement_suggestions
-- ----------------------------
CREATE INDEX "improvement_suggestions_idx_user_id" ON "public"."improvement_suggestions" USING btree (
    "user_id" "pg_catalog"."int8_ops" ASC NULLS LAST
    );

-- ----------------------------
-- Primary Key structure for table improvement_suggestions
-- ----------------------------
ALTER TABLE "public"."improvement_suggestions" ADD CONSTRAINT "improvement_suggestions_pkey" PRIMARY KEY ("suggestion_id");

-- ----------------------------
-- Indexes structure for table interview_experiences
-- ----------------------------
CREATE INDEX "interview_experiences_idx_experiences_company_created" ON "public"."interview_experiences" USING btree (
    "company_name" COLLATE "pg_catalog"."default" "pg_catalog"."text_ops" ASC NULLS LAST,
    "created_at" "pg_catalog"."timestamp_ops" ASC NULLS LAST
    );
CREATE INDEX "interview_experiences_idx_status" ON "public"."interview_experiences" USING btree (
    "status" COLLATE "pg_catalog"."default" "pg_catalog"."text_ops" ASC NULLS LAST
    );
CREATE INDEX "interview_experiences_idx_user_id" ON "public"."interview_experiences" USING btree (
    "user_id" "pg_catalog"."int8_ops" ASC NULLS LAST
    );

-- ----------------------------
-- Primary Key structure for table interview_experiences
-- ----------------------------
ALTER TABLE "public"."interview_experiences" ADD CONSTRAINT "interview_experiences_pkey" PRIMARY KEY ("post_id");

-- ----------------------------
-- Uniques structure for table interview_reports
-- ----------------------------
ALTER TABLE "public"."interview_reports" ADD CONSTRAINT "interview_reports_uk_session_id" UNIQUE ("session_id");

-- ----------------------------
-- Primary Key structure for table interview_reports
-- ----------------------------
ALTER TABLE "public"."interview_reports" ADD CONSTRAINT "interview_reports_pkey" PRIMARY KEY ("report_id");

-- ----------------------------
-- Indexes structure for table interview_schedules
-- ----------------------------
CREATE INDEX "interview_schedules_idx_application_id" ON "public"."interview_schedules" USING btree (
    "application_id" "pg_catalog"."int8_ops" ASC NULLS LAST
    );

-- ----------------------------
-- Primary Key structure for table interview_schedules
-- ----------------------------
ALTER TABLE "public"."interview_schedules" ADD CONSTRAINT "interview_schedules_pkey" PRIMARY KEY ("schedule_id");

-- ----------------------------
-- Indexes structure for table interview_sessions
-- ----------------------------
CREATE INDEX "interview_sessions_idx_status" ON "public"."interview_sessions" USING btree (
    "status" COLLATE "pg_catalog"."default" "pg_catalog"."text_ops" ASC NULLS LAST
    );
CREATE INDEX "interview_sessions_idx_user_id" ON "public"."interview_sessions" USING btree (
    "user_id" "pg_catalog"."int8_ops" ASC NULLS LAST
    );

-- ----------------------------
-- Primary Key structure for table interview_sessions
-- ----------------------------
ALTER TABLE "public"."interview_sessions" ADD CONSTRAINT "interview_sessions_pkey" PRIMARY KEY ("session_id");

-- ----------------------------
-- Indexes structure for table job_favorites
-- ----------------------------
CREATE INDEX "job_favorites_idx_user_created" ON "public"."job_favorites" USING btree (
    "user_id" "pg_catalog"."int8_ops" ASC NULLS LAST,
    "created_at" "pg_catalog"."timestamp_ops" ASC NULLS LAST
    );

-- ----------------------------
-- Uniques structure for table job_favorites
-- ----------------------------
ALTER TABLE "public"."job_favorites" ADD CONSTRAINT "job_favorites_uk_user_job" UNIQUE ("user_id", "job_id");

-- ----------------------------
-- Primary Key structure for table job_favorites
-- ----------------------------
ALTER TABLE "public"."job_favorites" ADD CONSTRAINT "job_favorites_pkey" PRIMARY KEY ("favorite_id");

-- ----------------------------
-- Uniques structure for table job_interview_templates
-- ----------------------------
ALTER TABLE "public"."job_interview_templates" ADD CONSTRAINT "job_interview_templates_uk_job" UNIQUE ("job_id");

-- ----------------------------
-- Primary Key structure for table job_interview_templates
-- ----------------------------
ALTER TABLE "public"."job_interview_templates" ADD CONSTRAINT "job_interview_templates_pkey" PRIMARY KEY ("template_id");

-- ----------------------------
-- Uniques structure for table job_seeker_profiles
-- ----------------------------
ALTER TABLE "public"."job_seeker_profiles" ADD CONSTRAINT "job_seeker_profiles_uk_user_id" UNIQUE ("user_id");

-- ----------------------------
-- Primary Key structure for table job_seeker_profiles
-- ----------------------------
ALTER TABLE "public"."job_seeker_profiles" ADD CONSTRAINT "job_seeker_profiles_pkey" PRIMARY KEY ("profile_id");

-- ----------------------------
-- Uniques structure for table job_skills
-- ----------------------------
ALTER TABLE "public"."job_skills" ADD CONSTRAINT "job_skills_uk_job_skill" UNIQUE ("job_id", "skill_id");

-- ----------------------------
-- Primary Key structure for table job_skills
-- ----------------------------
ALTER TABLE "public"."job_skills" ADD CONSTRAINT "job_skills_pkey" PRIMARY KEY ("id");

-- ----------------------------
-- Indexes structure for table jobs
-- ----------------------------
CREATE INDEX "jobs_idx_company_id" ON "public"."jobs" USING btree (
    "company_id" "pg_catalog"."int8_ops" ASC NULLS LAST
    );
CREATE INDEX "jobs_idx_jobs_publish_time" ON "public"."jobs" USING btree (
    "publish_time" "pg_catalog"."timestamp_ops" ASC NULLS LAST
    );
CREATE INDEX "jobs_idx_jobs_status_city" ON "public"."jobs" USING btree (
    "status" COLLATE "pg_catalog"."default" "pg_catalog"."text_ops" ASC NULLS LAST,
    "city" COLLATE "pg_catalog"."default" "pg_catalog"."text_ops" ASC NULLS LAST
    );

-- ----------------------------
-- Primary Key structure for table jobs
-- ----------------------------
ALTER TABLE "public"."jobs" ADD CONSTRAINT "jobs_pkey" PRIMARY KEY ("job_id");

-- ----------------------------
-- Primary Key structure for table learning_resources
-- ----------------------------
ALTER TABLE "public"."learning_resources" ADD CONSTRAINT "learning_resources_pkey" PRIMARY KEY ("resource_id");

-- ----------------------------
-- Primary Key structure for table model_versions
-- ----------------------------
ALTER TABLE "public"."model_versions" ADD CONSTRAINT "model_versions_pkey" PRIMARY KEY ("model_id");

-- ----------------------------
-- Uniques structure for table offers
-- ----------------------------
ALTER TABLE "public"."offers" ADD CONSTRAINT "offers_uk_application_id" UNIQUE ("application_id");

-- ----------------------------
-- Primary Key structure for table offers
-- ----------------------------
ALTER TABLE "public"."offers" ADD CONSTRAINT "offers_pkey" PRIMARY KEY ("offer_id");

-- ----------------------------
-- Indexes structure for table operation_logs
-- ----------------------------
CREATE INDEX "operation_logs_idx_operator_id" ON "public"."operation_logs" USING btree (
    "operator_id" "pg_catalog"."int8_ops" ASC NULLS LAST
    );

-- ----------------------------
-- Primary Key structure for table operation_logs
-- ----------------------------
ALTER TABLE "public"."operation_logs" ADD CONSTRAINT "operation_logs_pkey" PRIMARY KEY ("log_id");

-- ----------------------------
-- Uniques structure for table permissions
-- ----------------------------
ALTER TABLE "public"."permissions" ADD CONSTRAINT "permissions_uk_perm_code" UNIQUE ("perm_code");

-- ----------------------------
-- Primary Key structure for table permissions
-- ----------------------------
ALTER TABLE "public"."permissions" ADD CONSTRAINT "permissions_pkey" PRIMARY KEY ("perm_id");

-- ----------------------------
-- Indexes structure for table qa_records
-- ----------------------------
CREATE INDEX "qa_records_idx_session_id" ON "public"."qa_records" USING btree (
    "session_id" "pg_catalog"."int8_ops" ASC NULLS LAST
    );

-- ----------------------------
-- Primary Key structure for table qa_records
-- ----------------------------
ALTER TABLE "public"."qa_records" ADD CONSTRAINT "qa_records_pkey" PRIMARY KEY ("qa_id");

-- ----------------------------
-- Primary Key structure for table question_bank
-- ----------------------------
ALTER TABLE "public"."question_bank" ADD CONSTRAINT "question_bank_pkey" PRIMARY KEY ("question_id");

-- ----------------------------
-- Uniques structure for table question_skills
-- ----------------------------
ALTER TABLE "public"."question_skills" ADD CONSTRAINT "question_skills_uk_question_skill" UNIQUE ("question_id", "skill_id");

-- ----------------------------
-- Primary Key structure for table question_skills
-- ----------------------------
ALTER TABLE "public"."question_skills" ADD CONSTRAINT "question_skills_pkey" PRIMARY KEY ("id");

-- ----------------------------
-- Indexes structure for table resume_parsed
-- ----------------------------
CREATE INDEX "resume_parsed_idx_resume_id" ON "public"."resume_parsed" USING btree (
    "resume_id" "pg_catalog"."int8_ops" ASC NULLS LAST
    );

-- ----------------------------
-- Primary Key structure for table resume_parsed
-- ----------------------------
ALTER TABLE "public"."resume_parsed" ADD CONSTRAINT "resume_parsed_pkey" PRIMARY KEY ("parsed_id");

-- ----------------------------
-- Indexes structure for table resumes
-- ----------------------------
CREATE INDEX "resumes_idx_deleted_at" ON "public"."resumes" USING btree (
    "deleted_at" "pg_catalog"."timestamp_ops" ASC NULLS LAST
    );
CREATE INDEX "resumes_idx_resumes_user_default" ON "public"."resumes" USING btree (
    "user_id" "pg_catalog"."int8_ops" ASC NULLS LAST,
    "is_default" "pg_catalog"."bool_ops" ASC NULLS LAST,
    "updated_at" "pg_catalog"."timestamp_ops" ASC NULLS LAST
    );
CREATE INDEX "resumes_idx_user_id" ON "public"."resumes" USING btree (
    "user_id" "pg_catalog"."int8_ops" ASC NULLS LAST
    );

-- ----------------------------
-- Primary Key structure for table resumes
-- ----------------------------
ALTER TABLE "public"."resumes" ADD CONSTRAINT "resumes_pkey" PRIMARY KEY ("resume_id");

-- ----------------------------
-- Uniques structure for table role_permissions
-- ----------------------------
ALTER TABLE "public"."role_permissions" ADD CONSTRAINT "role_permissions_uk_role_perm" UNIQUE ("role_id", "perm_id");

-- ----------------------------
-- Primary Key structure for table role_permissions
-- ----------------------------
ALTER TABLE "public"."role_permissions" ADD CONSTRAINT "role_permissions_pkey" PRIMARY KEY ("id");

-- ----------------------------
-- Uniques structure for table roles
-- ----------------------------
ALTER TABLE "public"."roles" ADD CONSTRAINT "roles_uk_role_key" UNIQUE ("role_key");

-- ----------------------------
-- Primary Key structure for table roles
-- ----------------------------
ALTER TABLE "public"."roles" ADD CONSTRAINT "roles_pkey" PRIMARY KEY ("role_id");

-- ----------------------------
-- Indexes structure for table score_details
-- ----------------------------
CREATE INDEX "score_details_idx_qa_id" ON "public"."score_details" USING btree (
    "qa_id" "pg_catalog"."int8_ops" ASC NULLS LAST
    );

-- ----------------------------
-- Primary Key structure for table score_details
-- ----------------------------
ALTER TABLE "public"."score_details" ADD CONSTRAINT "score_details_pkey" PRIMARY KEY ("detail_id");

-- ----------------------------
-- Uniques structure for table skills
-- ----------------------------
ALTER TABLE "public"."skills" ADD CONSTRAINT "skills_uk_skill_name" UNIQUE ("skill_name");

-- ----------------------------
-- Primary Key structure for table skills
-- ----------------------------
ALTER TABLE "public"."skills" ADD CONSTRAINT "skills_pkey" PRIMARY KEY ("skill_id");

-- ----------------------------
-- Indexes structure for table study_plan_tasks
-- ----------------------------
CREATE INDEX "study_plan_tasks_idx_plan" ON "public"."study_plan_tasks" USING btree (
    "plan_id" "pg_catalog"."int8_ops" ASC NULLS LAST
    );

-- ----------------------------
-- Primary Key structure for table study_plan_tasks
-- ----------------------------
ALTER TABLE "public"."study_plan_tasks" ADD CONSTRAINT "study_plan_tasks_pkey" PRIMARY KEY ("task_id");

-- ----------------------------
-- Indexes structure for table study_plans
-- ----------------------------
CREATE INDEX "study_plans_idx_user" ON "public"."study_plans" USING btree (
    "user_id" "pg_catalog"."int8_ops" ASC NULLS LAST
    );

-- ----------------------------
-- Primary Key structure for table study_plans
-- ----------------------------
ALTER TABLE "public"."study_plans" ADD CONSTRAINT "study_plans_pkey" PRIMARY KEY ("plan_id");

-- ----------------------------
-- Indexes structure for table system_announcements
-- ----------------------------
CREATE INDEX "system_announcements_idx_announce_status_publish" ON "public"."system_announcements" USING btree (
    "status" COLLATE "pg_catalog"."default" "pg_catalog"."text_ops" ASC NULLS LAST,
    "publish_time" "pg_catalog"."timestamp_ops" ASC NULLS LAST
    );

-- ----------------------------
-- Primary Key structure for table system_announcements
-- ----------------------------
ALTER TABLE "public"."system_announcements" ADD CONSTRAINT "system_announcements_pkey" PRIMARY KEY ("announcement_id");

-- ----------------------------
-- Uniques structure for table teacher_profiles
-- ----------------------------
ALTER TABLE "public"."teacher_profiles" ADD CONSTRAINT "teacher_profiles_uk_user_id" UNIQUE ("user_id");

-- ----------------------------
-- Primary Key structure for table teacher_profiles
-- ----------------------------
ALTER TABLE "public"."teacher_profiles" ADD CONSTRAINT "teacher_profiles_pkey" PRIMARY KEY ("teacher_id");

-- ----------------------------
-- Uniques structure for table teacher_student
-- ----------------------------
ALTER TABLE "public"."teacher_student" ADD CONSTRAINT "teacher_student_uk_teacher_student" UNIQUE ("teacher_id", "student_id");

-- ----------------------------
-- Primary Key structure for table teacher_student
-- ----------------------------
ALTER TABLE "public"."teacher_student" ADD CONSTRAINT "teacher_student_pkey" PRIMARY KEY ("id");

-- ----------------------------
-- Indexes structure for table template_questions
-- ----------------------------
CREATE INDEX "template_questions_idx_template" ON "public"."template_questions" USING btree (
    "template_id" "pg_catalog"."int8_ops" ASC NULLS LAST
    );

-- ----------------------------
-- Primary Key structure for table template_questions
-- ----------------------------
ALTER TABLE "public"."template_questions" ADD CONSTRAINT "template_questions_pkey" PRIMARY KEY ("id");

-- ----------------------------
-- Indexes structure for table user_behavior_logs
-- ----------------------------
CREATE INDEX "user_behavior_logs_idx_target" ON "public"."user_behavior_logs" USING btree (
    "target_type" COLLATE "pg_catalog"."default" "pg_catalog"."text_ops" ASC NULLS LAST,
    "target_id" "pg_catalog"."int8_ops" ASC NULLS LAST
    );
CREATE INDEX "user_behavior_logs_idx_user_action" ON "public"."user_behavior_logs" USING btree (
    "user_id" "pg_catalog"."int8_ops" ASC NULLS LAST,
    "action_type" COLLATE "pg_catalog"."default" "pg_catalog"."text_ops" ASC NULLS LAST
    );

-- ----------------------------
-- Primary Key structure for table user_behavior_logs
-- ----------------------------
ALTER TABLE "public"."user_behavior_logs" ADD CONSTRAINT "user_behavior_logs_pkey" PRIMARY KEY ("log_id");

-- ----------------------------
-- Indexes structure for table user_notifications
-- ----------------------------
CREATE INDEX "user_notifications_idx_user_read" ON "public"."user_notifications" USING btree (
    "user_id" "pg_catalog"."int8_ops" ASC NULLS LAST,
    "is_read" "pg_catalog"."bool_ops" ASC NULLS LAST,
    "created_at" "pg_catalog"."timestamp_ops" ASC NULLS LAST
    );

-- ----------------------------
-- Primary Key structure for table user_notifications
-- ----------------------------
ALTER TABLE "public"."user_notifications" ADD CONSTRAINT "user_notifications_pkey" PRIMARY KEY ("notification_id");

-- ----------------------------
-- Uniques structure for table user_roles
-- ----------------------------
ALTER TABLE "public"."user_roles" ADD CONSTRAINT "user_roles_uk_user_role" UNIQUE ("user_id", "role_id");

-- ----------------------------
-- Primary Key structure for table user_roles
-- ----------------------------
ALTER TABLE "public"."user_roles" ADD CONSTRAINT "user_roles_pkey" PRIMARY KEY ("id");

-- ----------------------------
-- Indexes structure for table user_todo_items
-- ----------------------------
CREATE INDEX "user_todo_items_idx_user_status_priority" ON "public"."user_todo_items" USING btree (
    "user_id" "pg_catalog"."int8_ops" ASC NULLS LAST,
    "status" COLLATE "pg_catalog"."default" "pg_catalog"."text_ops" ASC NULLS LAST,
    "priority" COLLATE "pg_catalog"."default" "pg_catalog"."text_ops" ASC NULLS LAST
    );

-- ----------------------------
-- Primary Key structure for table user_todo_items
-- ----------------------------
ALTER TABLE "public"."user_todo_items" ADD CONSTRAINT "user_todo_items_pkey" PRIMARY KEY ("todo_id");

-- ----------------------------
-- Uniques structure for table users
-- ----------------------------
ALTER TABLE "public"."users" ADD CONSTRAINT "users_uk_username" UNIQUE ("username");
ALTER TABLE "public"."users" ADD CONSTRAINT "users_uk_phone" UNIQUE ("phone");
ALTER TABLE "public"."users" ADD CONSTRAINT "users_uk_email" UNIQUE ("email");

-- ----------------------------
-- Primary Key structure for table users
-- ----------------------------
ALTER TABLE "public"."users" ADD CONSTRAINT "users_pkey" PRIMARY KEY ("user_id");

-- ----------------------------
-- Foreign Keys structure for table ability_history
-- ----------------------------
ALTER TABLE "public"."ability_history" ADD CONSTRAINT "fk_ability_history_session" FOREIGN KEY ("interview_id") REFERENCES "public"."interview_sessions" ("session_id") ON DELETE SET NULL ON UPDATE CASCADE;
ALTER TABLE "public"."ability_history" ADD CONSTRAINT "fk_ability_history_user" FOREIGN KEY ("user_id") REFERENCES "public"."users" ("user_id") ON DELETE RESTRICT ON UPDATE CASCADE;

-- ----------------------------
-- Foreign Keys structure for table ability_radar
-- ----------------------------
ALTER TABLE "public"."ability_radar" ADD CONSTRAINT "fk_ability_radar_user" FOREIGN KEY ("user_id") REFERENCES "public"."users" ("user_id") ON DELETE RESTRICT ON UPDATE CASCADE;

-- ----------------------------
-- Foreign Keys structure for table admin_profiles
-- ----------------------------
ALTER TABLE "public"."admin_profiles" ADD CONSTRAINT "fk_admin_profiles_user" FOREIGN KEY ("user_id") REFERENCES "public"."users" ("user_id") ON DELETE RESTRICT ON UPDATE CASCADE;

-- ----------------------------
-- Foreign Keys structure for table annotations
-- ----------------------------
ALTER TABLE "public"."annotations" ADD CONSTRAINT "fk_annotations_hr" FOREIGN KEY ("hr_id") REFERENCES "public"."hr_profiles" ("hr_id") ON DELETE RESTRICT ON UPDATE CASCADE;
ALTER TABLE "public"."annotations" ADD CONSTRAINT "fk_annotations_qa" FOREIGN KEY ("qa_id") REFERENCES "public"."qa_records" ("qa_id") ON DELETE CASCADE ON UPDATE CASCADE;

-- ----------------------------
-- Foreign Keys structure for table application_status_logs
-- ----------------------------
ALTER TABLE "public"."application_status_logs" ADD CONSTRAINT "fk_application_status_logs_application" FOREIGN KEY ("application_id") REFERENCES "public"."applications" ("application_id") ON DELETE CASCADE ON UPDATE CASCADE;
ALTER TABLE "public"."application_status_logs" ADD CONSTRAINT "fk_application_status_logs_operator" FOREIGN KEY ("operator_id") REFERENCES "public"."users" ("user_id") ON DELETE SET NULL ON UPDATE CASCADE;

-- ----------------------------
-- Foreign Keys structure for table applications
-- ----------------------------
ALTER TABLE "public"."applications" ADD CONSTRAINT "fk_applications_job" FOREIGN KEY ("job_id") REFERENCES "public"."jobs" ("job_id") ON DELETE RESTRICT ON UPDATE CASCADE;
ALTER TABLE "public"."applications" ADD CONSTRAINT "fk_applications_resume" FOREIGN KEY ("resume_id") REFERENCES "public"."resumes" ("resume_id") ON DELETE RESTRICT ON UPDATE CASCADE;
ALTER TABLE "public"."applications" ADD CONSTRAINT "fk_applications_user" FOREIGN KEY ("user_id") REFERENCES "public"."users" ("user_id") ON DELETE RESTRICT ON UPDATE CASCADE;

-- ----------------------------
-- Foreign Keys structure for table company_reviews
-- ----------------------------
ALTER TABLE "public"."company_reviews" ADD CONSTRAINT "fk_company_reviews_company" FOREIGN KEY ("company_id") REFERENCES "public"."companies" ("company_id") ON DELETE CASCADE ON UPDATE CASCADE;
ALTER TABLE "public"."company_reviews" ADD CONSTRAINT "fk_company_reviews_user" FOREIGN KEY ("user_id") REFERENCES "public"."users" ("user_id") ON DELETE RESTRICT ON UPDATE CASCADE;

-- ----------------------------
-- Foreign Keys structure for table complaints
-- ----------------------------
ALTER TABLE "public"."complaints" ADD CONSTRAINT "fk_complaints_processor" FOREIGN KEY ("processed_by") REFERENCES "public"."users" ("user_id") ON DELETE SET NULL ON UPDATE CASCADE;
ALTER TABLE "public"."complaints" ADD CONSTRAINT "fk_complaints_user" FOREIGN KEY ("complainant_id") REFERENCES "public"."users" ("user_id") ON DELETE RESTRICT ON UPDATE CASCADE;

-- ----------------------------
-- Foreign Keys structure for table experience_collections
-- ----------------------------
ALTER TABLE "public"."experience_collections" ADD CONSTRAINT "fk_experience_collections_post" FOREIGN KEY ("post_id") REFERENCES "public"."interview_experiences" ("post_id") ON DELETE CASCADE ON UPDATE CASCADE;
ALTER TABLE "public"."experience_collections" ADD CONSTRAINT "fk_experience_collections_user" FOREIGN KEY ("user_id") REFERENCES "public"."users" ("user_id") ON DELETE CASCADE ON UPDATE CASCADE;

-- ----------------------------
-- Foreign Keys structure for table experience_tags
-- ----------------------------
ALTER TABLE "public"."experience_tags" ADD CONSTRAINT "fk_experience_tags_post" FOREIGN KEY ("post_id") REFERENCES "public"."interview_experiences" ("post_id") ON DELETE CASCADE ON UPDATE CASCADE;

-- ----------------------------
-- Foreign Keys structure for table group_issues
-- ----------------------------
ALTER TABLE "public"."group_issues" ADD CONSTRAINT "fk_group_issues_teacher" FOREIGN KEY ("teacher_id") REFERENCES "public"."users" ("user_id") ON DELETE RESTRICT ON UPDATE CASCADE;

-- ----------------------------
-- Foreign Keys structure for table hr_profiles
-- ----------------------------
ALTER TABLE "public"."hr_profiles" ADD CONSTRAINT "fk_hr_profiles_company" FOREIGN KEY ("company_id") REFERENCES "public"."companies" ("company_id") ON DELETE RESTRICT ON UPDATE CASCADE;
ALTER TABLE "public"."hr_profiles" ADD CONSTRAINT "fk_hr_profiles_user" FOREIGN KEY ("user_id") REFERENCES "public"."users" ("user_id") ON DELETE RESTRICT ON UPDATE CASCADE;

-- ----------------------------
-- Foreign Keys structure for table interview_experiences
-- ----------------------------
ALTER TABLE "public"."interview_experiences" ADD CONSTRAINT "fk_interview_experiences_user" FOREIGN KEY ("user_id") REFERENCES "public"."users" ("user_id") ON DELETE RESTRICT ON UPDATE CASCADE;

-- ----------------------------
-- Foreign Keys structure for table interview_reports
-- ----------------------------
ALTER TABLE "public"."interview_reports" ADD CONSTRAINT "fk_interview_reports_session" FOREIGN KEY ("session_id") REFERENCES "public"."interview_sessions" ("session_id") ON DELETE CASCADE ON UPDATE CASCADE;

-- ----------------------------
-- Foreign Keys structure for table interview_schedules
-- ----------------------------
ALTER TABLE "public"."interview_schedules" ADD CONSTRAINT "fk_interview_schedules_application" FOREIGN KEY ("application_id") REFERENCES "public"."applications" ("application_id") ON DELETE CASCADE ON UPDATE CASCADE;

-- ----------------------------
-- Foreign Keys structure for table interview_sessions
-- ----------------------------
ALTER TABLE "public"."interview_sessions" ADD CONSTRAINT "fk_interview_sessions_user" FOREIGN KEY ("user_id") REFERENCES "public"."users" ("user_id") ON DELETE RESTRICT ON UPDATE CASCADE;

-- ----------------------------
-- Foreign Keys structure for table job_favorites
-- ----------------------------
ALTER TABLE "public"."job_favorites" ADD CONSTRAINT "fk_job_favorites_job" FOREIGN KEY ("job_id") REFERENCES "public"."jobs" ("job_id") ON DELETE CASCADE ON UPDATE CASCADE;
ALTER TABLE "public"."job_favorites" ADD CONSTRAINT "fk_job_favorites_user" FOREIGN KEY ("user_id") REFERENCES "public"."users" ("user_id") ON DELETE CASCADE ON UPDATE CASCADE;

-- ----------------------------
-- Foreign Keys structure for table job_interview_templates
-- ----------------------------
ALTER TABLE "public"."job_interview_templates" ADD CONSTRAINT "fk_job_interview_templates_company" FOREIGN KEY ("company_id") REFERENCES "public"."companies" ("company_id") ON DELETE RESTRICT ON UPDATE CASCADE;
ALTER TABLE "public"."job_interview_templates" ADD CONSTRAINT "fk_job_interview_templates_job" FOREIGN KEY ("job_id") REFERENCES "public"."jobs" ("job_id") ON DELETE CASCADE ON UPDATE CASCADE;

-- ----------------------------
-- Foreign Keys structure for table job_seeker_profiles
-- ----------------------------
ALTER TABLE "public"."job_seeker_profiles" ADD CONSTRAINT "fk_job_seeker_profiles_user" FOREIGN KEY ("user_id") REFERENCES "public"."users" ("user_id") ON DELETE RESTRICT ON UPDATE CASCADE;

-- ----------------------------
-- Foreign Keys structure for table job_skills
-- ----------------------------
ALTER TABLE "public"."job_skills" ADD CONSTRAINT "fk_job_skills_job" FOREIGN KEY ("job_id") REFERENCES "public"."jobs" ("job_id") ON DELETE CASCADE ON UPDATE CASCADE;
ALTER TABLE "public"."job_skills" ADD CONSTRAINT "fk_job_skills_skill" FOREIGN KEY ("skill_id") REFERENCES "public"."skills" ("skill_id") ON DELETE RESTRICT ON UPDATE CASCADE;

-- ----------------------------
-- Foreign Keys structure for table jobs
-- ----------------------------
ALTER TABLE "public"."jobs" ADD CONSTRAINT "fk_jobs_company" FOREIGN KEY ("company_id") REFERENCES "public"."companies" ("company_id") ON DELETE RESTRICT ON UPDATE CASCADE;

-- ----------------------------
-- Foreign Keys structure for table offers
-- ----------------------------
ALTER TABLE "public"."offers" ADD CONSTRAINT "fk_offers_application" FOREIGN KEY ("application_id") REFERENCES "public"."applications" ("application_id") ON DELETE CASCADE ON UPDATE CASCADE;

-- ----------------------------
-- Foreign Keys structure for table qa_records
-- ----------------------------
ALTER TABLE "public"."qa_records" ADD CONSTRAINT "fk_qa_records_session" FOREIGN KEY ("session_id") REFERENCES "public"."interview_sessions" ("session_id") ON DELETE CASCADE ON UPDATE CASCADE;

-- ----------------------------
-- Foreign Keys structure for table question_skills
-- ----------------------------
ALTER TABLE "public"."question_skills" ADD CONSTRAINT "fk_question_skills_question" FOREIGN KEY ("question_id") REFERENCES "public"."question_bank" ("question_id") ON DELETE CASCADE ON UPDATE CASCADE;
ALTER TABLE "public"."question_skills" ADD CONSTRAINT "fk_question_skills_skill" FOREIGN KEY ("skill_id") REFERENCES "public"."skills" ("skill_id") ON DELETE RESTRICT ON UPDATE CASCADE;

-- ----------------------------
-- Foreign Keys structure for table resume_parsed
-- ----------------------------
ALTER TABLE "public"."resume_parsed" ADD CONSTRAINT "fk_resume_parsed_resume" FOREIGN KEY ("resume_id") REFERENCES "public"."resumes" ("resume_id") ON DELETE CASCADE ON UPDATE CASCADE;

-- ----------------------------
-- Foreign Keys structure for table resumes
-- ----------------------------
ALTER TABLE "public"."resumes" ADD CONSTRAINT "fk_resumes_user" FOREIGN KEY ("user_id") REFERENCES "public"."users" ("user_id") ON DELETE RESTRICT ON UPDATE CASCADE;

-- ----------------------------
-- Foreign Keys structure for table role_permissions
-- ----------------------------
ALTER TABLE "public"."role_permissions" ADD CONSTRAINT "fk_role_permissions_perm" FOREIGN KEY ("perm_id") REFERENCES "public"."permissions" ("perm_id") ON DELETE CASCADE ON UPDATE CASCADE;
ALTER TABLE "public"."role_permissions" ADD CONSTRAINT "fk_role_permissions_role" FOREIGN KEY ("role_id") REFERENCES "public"."roles" ("role_id") ON DELETE CASCADE ON UPDATE CASCADE;

-- ----------------------------
-- Foreign Keys structure for table score_details
-- ----------------------------
ALTER TABLE "public"."score_details" ADD CONSTRAINT "fk_score_details_qa" FOREIGN KEY ("qa_id") REFERENCES "public"."qa_records" ("qa_id") ON DELETE CASCADE ON UPDATE CASCADE;

-- ----------------------------
-- Foreign Keys structure for table study_plan_tasks
-- ----------------------------
ALTER TABLE "public"."study_plan_tasks" ADD CONSTRAINT "fk_study_plan_tasks_plan" FOREIGN KEY ("plan_id") REFERENCES "public"."study_plans" ("plan_id") ON DELETE CASCADE ON UPDATE CASCADE;

-- ----------------------------
-- Foreign Keys structure for table study_plans
-- ----------------------------
ALTER TABLE "public"."study_plans" ADD CONSTRAINT "fk_study_plans_job" FOREIGN KEY ("target_job_id") REFERENCES "public"."jobs" ("job_id") ON DELETE SET NULL ON UPDATE CASCADE;
ALTER TABLE "public"."study_plans" ADD CONSTRAINT "fk_study_plans_user" FOREIGN KEY ("user_id") REFERENCES "public"."users" ("user_id") ON DELETE CASCADE ON UPDATE CASCADE;

-- ----------------------------
-- Foreign Keys structure for table system_announcements
-- ----------------------------
ALTER TABLE "public"."system_announcements" ADD CONSTRAINT "fk_system_announcements_publisher" FOREIGN KEY ("publisher_id") REFERENCES "public"."users" ("user_id") ON DELETE SET NULL ON UPDATE CASCADE;

-- ----------------------------
-- Foreign Keys structure for table template_questions
-- ----------------------------
ALTER TABLE "public"."template_questions" ADD CONSTRAINT "fk_template_questions_question" FOREIGN KEY ("question_id") REFERENCES "public"."question_bank" ("question_id") ON DELETE RESTRICT ON UPDATE CASCADE;
ALTER TABLE "public"."template_questions" ADD CONSTRAINT "fk_template_questions_template" FOREIGN KEY ("template_id") REFERENCES "public"."job_interview_templates" ("template_id") ON DELETE CASCADE ON UPDATE CASCADE;

-- ----------------------------
-- Foreign Keys structure for table user_behavior_logs
-- ----------------------------
ALTER TABLE "public"."user_behavior_logs" ADD CONSTRAINT "fk_user_behavior_logs_user" FOREIGN KEY ("user_id") REFERENCES "public"."users" ("user_id") ON DELETE CASCADE ON UPDATE CASCADE;

-- ----------------------------
-- Foreign Keys structure for table user_notifications
-- ----------------------------
ALTER TABLE "public"."user_notifications" ADD CONSTRAINT "fk_user_notifications_user" FOREIGN KEY ("user_id") REFERENCES "public"."users" ("user_id") ON DELETE CASCADE ON UPDATE CASCADE;

-- ----------------------------
-- Foreign Keys structure for table user_roles
-- ----------------------------
ALTER TABLE "public"."user_roles" ADD CONSTRAINT "fk_user_roles_role" FOREIGN KEY ("role_id") REFERENCES "public"."roles" ("role_id") ON DELETE RESTRICT ON UPDATE CASCADE;
ALTER TABLE "public"."user_roles" ADD CONSTRAINT "fk_user_roles_user" FOREIGN KEY ("user_id") REFERENCES "public"."users" ("user_id") ON DELETE CASCADE ON UPDATE CASCADE;

-- ----------------------------
-- Foreign Keys structure for table user_todo_items
-- ----------------------------
ALTER TABLE "public"."user_todo_items" ADD CONSTRAINT "fk_user_todo_items_user" FOREIGN KEY ("user_id") REFERENCES "public"."users" ("user_id") ON DELETE CASCADE ON UPDATE CASCADE;
