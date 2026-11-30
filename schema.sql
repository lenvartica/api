-- contenttypes.0001_initial
--
-- Create model ContentType
--
CREATE TABLE "django_content_type" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "name" varchar(100) NOT NULL, "app_label" varchar(100) NOT NULL, "model" varchar(100) NOT NULL);
--
-- Alter unique_together for contenttype (1 constraint(s))
--
CREATE UNIQUE INDEX "django_content_type_app_label_model_76bd3d3b_uniq" ON "django_content_type" ("app_label", "model");

-- auth.0001_initial
--
-- Create model Permission
--
CREATE TABLE "auth_permission" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "name" varchar(50) NOT NULL, "content_type_id" integer NOT NULL REFERENCES "django_content_type" ("id") DEFERRABLE INITIALLY DEFERRED, "codename" varchar(100) NOT NULL);
--
-- Create model Group
--
CREATE TABLE "auth_group" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "name" varchar(80) NOT NULL UNIQUE);
CREATE TABLE "auth_group_permissions" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "group_id" integer NOT NULL REFERENCES "auth_group" ("id") DEFERRABLE INITIALLY DEFERRED, "permission_id" integer NOT NULL REFERENCES "auth_permission" ("id") DEFERRABLE INITIALLY DEFERRED);
--
-- Create model User
--
CREATE TABLE "auth_user" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "password" varchar(128) NOT NULL, "last_login" datetime NOT NULL, "is_superuser" bool NOT NULL, "username" varchar(30) NOT NULL UNIQUE, "first_name" varchar(30) NOT NULL, "last_name" varchar(30) NOT NULL, "email" varchar(75) NOT NULL, "is_staff" bool NOT NULL, "is_active" bool NOT NULL, "date_joined" datetime NOT NULL);
CREATE TABLE "auth_user_groups" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "user_id" integer NOT NULL REFERENCES "auth_user" ("id") DEFERRABLE INITIALLY DEFERRED, "group_id" integer NOT NULL REFERENCES "auth_group" ("id") DEFERRABLE INITIALLY DEFERRED);
CREATE TABLE "auth_user_user_permissions" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "user_id" integer NOT NULL REFERENCES "auth_user" ("id") DEFERRABLE INITIALLY DEFERRED, "permission_id" integer NOT NULL REFERENCES "auth_permission" ("id") DEFERRABLE INITIALLY DEFERRED);
CREATE UNIQUE INDEX "auth_permission_content_type_id_codename_01ab375a_uniq" ON "auth_permission" ("content_type_id", "codename");
CREATE INDEX "auth_permission_content_type_id_2f476e4b" ON "auth_permission" ("content_type_id");
CREATE UNIQUE INDEX "auth_group_permissions_group_id_permission_id_0cd325b0_uniq" ON "auth_group_permissions" ("group_id", "permission_id");
CREATE INDEX "auth_group_permissions_group_id_b120cbf9" ON "auth_group_permissions" ("group_id");
CREATE INDEX "auth_group_permissions_permission_id_84c5c92e" ON "auth_group_permissions" ("permission_id");
CREATE UNIQUE INDEX "auth_user_groups_user_id_group_id_94350c0c_uniq" ON "auth_user_groups" ("user_id", "group_id");
CREATE INDEX "auth_user_groups_user_id_6a12ed8b" ON "auth_user_groups" ("user_id");
CREATE INDEX "auth_user_groups_group_id_97559544" ON "auth_user_groups" ("group_id");
CREATE UNIQUE INDEX "auth_user_user_permissions_user_id_permission_id_14a6b632_uniq" ON "auth_user_user_permissions" ("user_id", "permission_id");
CREATE INDEX "auth_user_user_permissions_user_id_a95ead1b" ON "auth_user_user_permissions" ("user_id");
CREATE INDEX "auth_user_user_permissions_permission_id_1fbb5f2c" ON "auth_user_user_permissions" ("permission_id");

-- admin.0001_initial
--
-- Create model LogEntry
--
CREATE TABLE "django_admin_log" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "action_time" datetime NOT NULL, "object_id" text NULL, "object_repr" varchar(200) NOT NULL, "action_flag" smallint unsigned NOT NULL CHECK ("action_flag" >= 0), "change_message" text NOT NULL, "content_type_id" integer NULL REFERENCES "django_content_type" ("id") DEFERRABLE INITIALLY DEFERRED, "user_id" integer NOT NULL REFERENCES "auth_user" ("id") DEFERRABLE INITIALLY DEFERRED);
CREATE INDEX "django_admin_log_content_type_id_c4bce8eb" ON "django_admin_log" ("content_type_id");
CREATE INDEX "django_admin_log_user_id_c564eba6" ON "django_admin_log" ("user_id");

-- admin.0002_logentry_remove_auto_add
--
-- Alter field action_time on logentry
--
CREATE TABLE "new__django_admin_log" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "action_time" datetime NOT NULL, "object_id" text NULL, "object_repr" varchar(200) NOT NULL, "action_flag" smallint unsigned NOT NULL CHECK ("action_flag" >= 0), "change_message" text NOT NULL, "content_type_id" integer NULL REFERENCES "django_content_type" ("id") DEFERRABLE INITIALLY DEFERRED, "user_id" integer NOT NULL REFERENCES "auth_user" ("id") DEFERRABLE INITIALLY DEFERRED);
INSERT INTO "new__django_admin_log" ("id", "object_id", "object_repr", "action_flag", "change_message", "content_type_id", "user_id", "action_time") SELECT "id", "object_id", "object_repr", "action_flag", "change_message", "content_type_id", "user_id", "action_time" FROM "django_admin_log";
DROP TABLE "django_admin_log";
ALTER TABLE "new__django_admin_log" RENAME TO "django_admin_log";
CREATE INDEX "django_admin_log_content_type_id_c4bce8eb" ON "django_admin_log" ("content_type_id");
CREATE INDEX "django_admin_log_user_id_c564eba6" ON "django_admin_log" ("user_id");

-- admin.0003_logentry_add_action_flag_choices
--
-- Alter field action_flag on logentry
--
-- (no-op)

-- contenttypes.0002_remove_content_type_name
--
-- Change Meta options on contenttype
--
-- (no-op)
--
-- Alter field name on contenttype
--
CREATE TABLE "new__django_content_type" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "name" varchar(100) NULL, "app_label" varchar(100) NOT NULL, "model" varchar(100) NOT NULL);
INSERT INTO "new__django_content_type" ("id", "app_label", "model", "name") SELECT "id", "app_label", "model", "name" FROM "django_content_type";
DROP TABLE "django_content_type";
ALTER TABLE "new__django_content_type" RENAME TO "django_content_type";
CREATE UNIQUE INDEX "django_content_type_app_label_model_76bd3d3b_uniq" ON "django_content_type" ("app_label", "model");
--
-- Raw Python operation
--
-- THIS OPERATION CANNOT BE WRITTEN AS SQL
--
-- Remove field name from contenttype
--
ALTER TABLE "django_content_type" DROP COLUMN "name";

-- auth.0002_alter_permission_name_max_length
--
-- Alter field name on permission
--
CREATE TABLE "new__auth_permission" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "name" varchar(255) NOT NULL, "content_type_id" integer NOT NULL REFERENCES "django_content_type" ("id") DEFERRABLE INITIALLY DEFERRED, "codename" varchar(100) NOT NULL);
INSERT INTO "new__auth_permission" ("id", "content_type_id", "codename", "name") SELECT "id", "content_type_id", "codename", "name" FROM "auth_permission";
DROP TABLE "auth_permission";
ALTER TABLE "new__auth_permission" RENAME TO "auth_permission";
CREATE UNIQUE INDEX "auth_permission_content_type_id_codename_01ab375a_uniq" ON "auth_permission" ("content_type_id", "codename");
CREATE INDEX "auth_permission_content_type_id_2f476e4b" ON "auth_permission" ("content_type_id");

-- auth.0003_alter_user_email_max_length
--
-- Alter field email on user
--
CREATE TABLE "new__auth_user" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "email" varchar(254) NOT NULL, "password" varchar(128) NOT NULL, "last_login" datetime NOT NULL, "is_superuser" bool NOT NULL, "username" varchar(30) NOT NULL UNIQUE, "first_name" varchar(30) NOT NULL, "last_name" varchar(30) NOT NULL, "is_staff" bool NOT NULL, "is_active" bool NOT NULL, "date_joined" datetime NOT NULL);
INSERT INTO "new__auth_user" ("id", "password", "last_login", "is_superuser", "username", "first_name", "last_name", "is_staff", "is_active", "date_joined", "email") SELECT "id", "password", "last_login", "is_superuser", "username", "first_name", "last_name", "is_staff", "is_active", "date_joined", "email" FROM "auth_user";
DROP TABLE "auth_user";
ALTER TABLE "new__auth_user" RENAME TO "auth_user";

-- auth.0004_alter_user_username_opts
--
-- Alter field username on user
--
-- (no-op)

-- auth.0005_alter_user_last_login_null
--
-- Alter field last_login on user
--
CREATE TABLE "new__auth_user" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "last_login" datetime NULL, "password" varchar(128) NOT NULL, "is_superuser" bool NOT NULL, "username" varchar(30) NOT NULL UNIQUE, "first_name" varchar(30) NOT NULL, "last_name" varchar(30) NOT NULL, "email" varchar(254) NOT NULL, "is_staff" bool NOT NULL, "is_active" bool NOT NULL, "date_joined" datetime NOT NULL);
INSERT INTO "new__auth_user" ("id", "password", "is_superuser", "username", "first_name", "last_name", "email", "is_staff", "is_active", "date_joined", "last_login") SELECT "id", "password", "is_superuser", "username", "first_name", "last_name", "email", "is_staff", "is_active", "date_joined", "last_login" FROM "auth_user";
DROP TABLE "auth_user";
ALTER TABLE "new__auth_user" RENAME TO "auth_user";

-- auth.0006_require_contenttypes_0002


-- auth.0007_alter_validators_add_error_messages
--
-- Alter field username on user
--
-- (no-op)

-- auth.0008_alter_user_username_max_length
--
-- Alter field username on user
--
CREATE TABLE "new__auth_user" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "username" varchar(150) NOT NULL UNIQUE, "password" varchar(128) NOT NULL, "last_login" datetime NULL, "is_superuser" bool NOT NULL, "first_name" varchar(30) NOT NULL, "last_name" varchar(30) NOT NULL, "email" varchar(254) NOT NULL, "is_staff" bool NOT NULL, "is_active" bool NOT NULL, "date_joined" datetime NOT NULL);
INSERT INTO "new__auth_user" ("id", "password", "last_login", "is_superuser", "first_name", "last_name", "email", "is_staff", "is_active", "date_joined", "username") SELECT "id", "password", "last_login", "is_superuser", "first_name", "last_name", "email", "is_staff", "is_active", "date_joined", "username" FROM "auth_user";
DROP TABLE "auth_user";
ALTER TABLE "new__auth_user" RENAME TO "auth_user";

-- auth.0009_alter_user_last_name_max_length
--
-- Alter field last_name on user
--
CREATE TABLE "new__auth_user" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "last_name" varchar(150) NOT NULL, "password" varchar(128) NOT NULL, "last_login" datetime NULL, "is_superuser" bool NOT NULL, "username" varchar(150) NOT NULL UNIQUE, "first_name" varchar(30) NOT NULL, "email" varchar(254) NOT NULL, "is_staff" bool NOT NULL, "is_active" bool NOT NULL, "date_joined" datetime NOT NULL);
INSERT INTO "new__auth_user" ("id", "password", "last_login", "is_superuser", "username", "first_name", "email", "is_staff", "is_active", "date_joined", "last_name") SELECT "id", "password", "last_login", "is_superuser", "username", "first_name", "email", "is_staff", "is_active", "date_joined", "last_name" FROM "auth_user";
DROP TABLE "auth_user";
ALTER TABLE "new__auth_user" RENAME TO "auth_user";

-- auth.0010_alter_group_name_max_length
--
-- Alter field name on group
--
CREATE TABLE "new__auth_group" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "name" varchar(150) NOT NULL UNIQUE);
INSERT INTO "new__auth_group" ("id", "name") SELECT "id", "name" FROM "auth_group";
DROP TABLE "auth_group";
ALTER TABLE "new__auth_group" RENAME TO "auth_group";

-- auth.0011_update_proxy_permissions
--
-- Raw Python operation
--
-- THIS OPERATION CANNOT BE WRITTEN AS SQL

-- auth.0012_alter_user_first_name_max_length
--
-- Alter field first_name on user
--
CREATE TABLE "new__auth_user" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "first_name" varchar(150) NOT NULL, "password" varchar(128) NOT NULL, "last_login" datetime NULL, "is_superuser" bool NOT NULL, "username" varchar(150) NOT NULL UNIQUE, "last_name" varchar(150) NOT NULL, "email" varchar(254) NOT NULL, "is_staff" bool NOT NULL, "is_active" bool NOT NULL, "date_joined" datetime NOT NULL);
INSERT INTO "new__auth_user" ("id", "password", "last_login", "is_superuser", "username", "last_name", "email", "is_staff", "is_active", "date_joined", "first_name") SELECT "id", "password", "last_login", "is_superuser", "username", "last_name", "email", "is_staff", "is_active", "date_joined", "first_name" FROM "auth_user";
DROP TABLE "auth_user";
ALTER TABLE "new__auth_user" RENAME TO "auth_user";

-- hub.0001_initial
--
-- Create model API
--
CREATE TABLE "hub_api" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "name" varchar(120) NOT NULL, "slug" varchar(50) NOT NULL UNIQUE, "description" text NOT NULL, "category" varchar(60) NOT NULL, "version" varchar(20) NOT NULL, "path" varchar(240) NOT NULL, "method" varchar(10) NOT NULL, "authentication" bool NOT NULL, "published" bool NOT NULL, "status" varchar(30) NOT NULL, "updated" datetime NOT NULL);
--
-- Create model APIKey
--
CREATE TABLE "hub_apikey" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "name" varchar(80) NOT NULL, "prefix" varchar(30) NOT NULL, "digest" varchar(64) NOT NULL UNIQUE, "scope" varchar(20) NOT NULL, "created" datetime NOT NULL, "expires" datetime NOT NULL, "revoked" bool NOT NULL, "user_id" integer NOT NULL REFERENCES "auth_user" ("id") DEFERRABLE INITIALLY DEFERRED);
--
-- Create model Audit
--
CREATE TABLE "hub_audit" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "event" varchar(120) NOT NULL, "created" datetime NOT NULL, "user_id" integer NULL REFERENCES "auth_user" ("id") DEFERRABLE INITIALLY DEFERRED);
--
-- Create model SavedRequest
--
CREATE TABLE "hub_savedrequest" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "name" varchar(100) NOT NULL, "path" varchar(240) NOT NULL, "created" datetime NOT NULL, "user_id" integer NOT NULL REFERENCES "auth_user" ("id") DEFERRABLE INITIALLY DEFERRED);
--
-- Create model Usage
--
CREATE TABLE "hub_usage" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "path" varchar(240) NOT NULL, "method" varchar(10) NOT NULL, "status" integer NOT NULL, "milliseconds" real NOT NULL, "created" datetime NOT NULL, "key_id" bigint NULL REFERENCES "hub_apikey" ("id") DEFERRABLE INITIALLY DEFERRED, "user_id" integer NULL REFERENCES "auth_user" ("id") DEFERRABLE INITIALLY DEFERRED);
CREATE INDEX "hub_apikey_user_id_1da647c8" ON "hub_apikey" ("user_id");
CREATE INDEX "hub_audit_user_id_1af1c7af" ON "hub_audit" ("user_id");
CREATE INDEX "hub_savedrequest_user_id_38ab28f8" ON "hub_savedrequest" ("user_id");
CREATE INDEX "hub_usage_created_c30b5f22" ON "hub_usage" ("created");
CREATE INDEX "hub_usage_key_id_16f5c938" ON "hub_usage" ("key_id");
CREATE INDEX "hub_usage_user_id_11c970b8" ON "hub_usage" ("user_id");

-- hub.0002_api_base_url_api_created_api_documentation_and_more
--
-- Add field base_url to api
--
CREATE TABLE "new__hub_api" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "base_url" varchar(200) NOT NULL, "name" varchar(120) NOT NULL, "slug" varchar(50) NOT NULL UNIQUE, "description" text NOT NULL, "category" varchar(60) NOT NULL, "version" varchar(20) NOT NULL, "path" varchar(240) NOT NULL, "method" varchar(10) NOT NULL, "authentication" bool NOT NULL, "published" bool NOT NULL, "status" varchar(30) NOT NULL, "updated" datetime NOT NULL);
INSERT INTO "new__hub_api" ("id", "name", "slug", "description", "category", "version", "path", "method", "authentication", "published", "status", "updated", "base_url") SELECT "id", "name", "slug", "description", "category", "version", "path", "method", "authentication", "published", "status", "updated", '' FROM "hub_api";
DROP TABLE "hub_api";
ALTER TABLE "new__hub_api" RENAME TO "hub_api";
--
-- Add field created to api
--
CREATE TABLE "new__hub_api" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "name" varchar(120) NOT NULL, "slug" varchar(50) NOT NULL UNIQUE, "description" text NOT NULL, "category" varchar(60) NOT NULL, "version" varchar(20) NOT NULL, "path" varchar(240) NOT NULL, "method" varchar(10) NOT NULL, "authentication" bool NOT NULL, "published" bool NOT NULL, "status" varchar(30) NOT NULL, "updated" datetime NOT NULL, "base_url" varchar(200) NOT NULL, "created" datetime NULL);
INSERT INTO "new__hub_api" ("id", "name", "slug", "description", "category", "version", "path", "method", "authentication", "published", "status", "updated", "base_url", "created") SELECT "id", "name", "slug", "description", "category", "version", "path", "method", "authentication", "published", "status", "updated", "base_url", '2026-11-30 12:33:45.568968' FROM "hub_api";
DROP TABLE "hub_api";
ALTER TABLE "new__hub_api" RENAME TO "hub_api";
--
-- Add field documentation to api
--
CREATE TABLE "new__hub_api" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "name" varchar(120) NOT NULL, "slug" varchar(50) NOT NULL UNIQUE, "description" text NOT NULL, "category" varchar(60) NOT NULL, "version" varchar(20) NOT NULL, "path" varchar(240) NOT NULL, "method" varchar(10) NOT NULL, "authentication" bool NOT NULL, "published" bool NOT NULL, "status" varchar(30) NOT NULL, "updated" datetime NOT NULL, "base_url" varchar(200) NOT NULL, "created" datetime NULL, "documentation" text NOT NULL);
INSERT INTO "new__hub_api" ("id", "name", "slug", "description", "category", "version", "path", "method", "authentication", "published", "status", "updated", "base_url", "created", "documentation") SELECT "id", "name", "slug", "description", "category", "version", "path", "method", "authentication", "published", "status", "updated", "base_url", "created", '' FROM "hub_api";
DROP TABLE "hub_api";
ALTER TABLE "new__hub_api" RENAME TO "hub_api";
--
-- Add field free_access to api
--
CREATE TABLE "new__hub_api" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "name" varchar(120) NOT NULL, "slug" varchar(50) NOT NULL UNIQUE, "description" text NOT NULL, "category" varchar(60) NOT NULL, "version" varchar(20) NOT NULL, "path" varchar(240) NOT NULL, "method" varchar(10) NOT NULL, "authentication" bool NOT NULL, "published" bool NOT NULL, "status" varchar(30) NOT NULL, "updated" datetime NOT NULL, "base_url" varchar(200) NOT NULL, "created" datetime NULL, "documentation" text NOT NULL, "free_access" bool NOT NULL);
INSERT INTO "new__hub_api" ("id", "name", "slug", "description", "category", "version", "path", "method", "authentication", "published", "status", "updated", "base_url", "created", "documentation", "free_access") SELECT "id", "name", "slug", "description", "category", "version", "path", "method", "authentication", "published", "status", "updated", "base_url", "created", "documentation", 1 FROM "hub_api";
DROP TABLE "hub_api";
ALTER TABLE "new__hub_api" RENAME TO "hub_api";
--
-- Add field monitor_enabled to api
--
CREATE TABLE "new__hub_api" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "name" varchar(120) NOT NULL, "slug" varchar(50) NOT NULL UNIQUE, "description" text NOT NULL, "category" varchar(60) NOT NULL, "version" varchar(20) NOT NULL, "path" varchar(240) NOT NULL, "method" varchar(10) NOT NULL, "authentication" bool NOT NULL, "published" bool NOT NULL, "status" varchar(30) NOT NULL, "updated" datetime NOT NULL, "base_url" varchar(200) NOT NULL, "created" datetime NULL, "documentation" text NOT NULL, "free_access" bool NOT NULL, "monitor_enabled" bool NOT NULL);
INSERT INTO "new__hub_api" ("id", "name", "slug", "description", "category", "version", "path", "method", "authentication", "published", "status", "updated", "base_url", "created", "documentation", "free_access", "monitor_enabled") SELECT "id", "name", "slug", "description", "category", "version", "path", "method", "authentication", "published", "status", "updated", "base_url", "created", "documentation", "free_access", 0 FROM "hub_api";
DROP TABLE "hub_api";
ALTER TABLE "new__hub_api" RENAME TO "hub_api";
--
-- Add field owner to api
--
ALTER TABLE "hub_api" ADD COLUMN "owner_id" integer NULL REFERENCES "auth_user" ("id") DEFERRABLE INITIALLY DEFERRED;
--
-- Add field rate_limit to api
--
CREATE TABLE "new__hub_api" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "name" varchar(120) NOT NULL, "slug" varchar(50) NOT NULL UNIQUE, "description" text NOT NULL, "category" varchar(60) NOT NULL, "version" varchar(20) NOT NULL, "path" varchar(240) NOT NULL, "method" varchar(10) NOT NULL, "authentication" bool NOT NULL, "published" bool NOT NULL, "status" varchar(30) NOT NULL, "updated" datetime NOT NULL, "base_url" varchar(200) NOT NULL, "created" datetime NULL, "documentation" text NOT NULL, "free_access" bool NOT NULL, "monitor_enabled" bool NOT NULL, "owner_id" integer NULL REFERENCES "auth_user" ("id") DEFERRABLE INITIALLY DEFERRED, "rate_limit" integer unsigned NOT NULL CHECK ("rate_limit" >= 0));
INSERT INTO "new__hub_api" ("id", "name", "slug", "description", "category", "version", "path", "method", "authentication", "published", "status", "updated", "base_url", "created", "documentation", "free_access", "monitor_enabled", "owner_id", "rate_limit") SELECT "id", "name", "slug", "description", "category", "version", "path", "method", "authentication", "published", "status", "updated", "base_url", "created", "documentation", "free_access", "monitor_enabled", "owner_id", 60 FROM "hub_api";
DROP TABLE "hub_api";
ALTER TABLE "new__hub_api" RENAME TO "hub_api";
CREATE INDEX "hub_api_owner_id_ab2bb63d" ON "hub_api" ("owner_id");
--
-- Add field tags to api
--
CREATE TABLE "new__hub_api" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "name" varchar(120) NOT NULL, "slug" varchar(50) NOT NULL UNIQUE, "description" text NOT NULL, "category" varchar(60) NOT NULL, "version" varchar(20) NOT NULL, "path" varchar(240) NOT NULL, "method" varchar(10) NOT NULL, "authentication" bool NOT NULL, "published" bool NOT NULL, "status" varchar(30) NOT NULL, "updated" datetime NOT NULL, "base_url" varchar(200) NOT NULL, "created" datetime NULL, "documentation" text NOT NULL, "free_access" bool NOT NULL, "monitor_enabled" bool NOT NULL, "owner_id" integer NULL REFERENCES "auth_user" ("id") DEFERRABLE INITIALLY DEFERRED, "rate_limit" integer unsigned NOT NULL CHECK ("rate_limit" >= 0), "tags" varchar(240) NOT NULL);
INSERT INTO "new__hub_api" ("id", "name", "slug", "description", "category", "version", "path", "method", "authentication", "published", "status", "updated", "base_url", "created", "documentation", "free_access", "monitor_enabled", "owner_id", "rate_limit", "tags") SELECT "id", "name", "slug", "description", "category", "version", "path", "method", "authentication", "published", "status", "updated", "base_url", "created", "documentation", "free_access", "monitor_enabled", "owner_id", "rate_limit", '' FROM "hub_api";
DROP TABLE "hub_api";
ALTER TABLE "new__hub_api" RENAME TO "hub_api";
CREATE INDEX "hub_api_owner_id_ab2bb63d" ON "hub_api" ("owner_id");
--
-- Add field allowed_ips to apikey
--
CREATE TABLE "new__hub_apikey" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "name" varchar(80) NOT NULL, "prefix" varchar(30) NOT NULL, "digest" varchar(64) NOT NULL UNIQUE, "scope" varchar(20) NOT NULL, "created" datetime NOT NULL, "expires" datetime NOT NULL, "revoked" bool NOT NULL, "user_id" integer NOT NULL REFERENCES "auth_user" ("id") DEFERRABLE INITIALLY DEFERRED, "allowed_ips" text NOT NULL CHECK ((JSON_VALID("allowed_ips") OR "allowed_ips" IS NULL)));
INSERT INTO "new__hub_apikey" ("id", "name", "prefix", "digest", "scope", "created", "expires", "revoked", "user_id", "allowed_ips") SELECT "id", "name", "prefix", "digest", "scope", "created", "expires", "revoked", "user_id", '[]' FROM "hub_apikey";
DROP TABLE "hub_apikey";
ALTER TABLE "new__hub_apikey" RENAME TO "hub_apikey";
CREATE INDEX "hub_apikey_user_id_1da647c8" ON "hub_apikey" ("user_id");
--
-- Add field allowed_origins to apikey
--
CREATE TABLE "new__hub_apikey" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "name" varchar(80) NOT NULL, "prefix" varchar(30) NOT NULL, "digest" varchar(64) NOT NULL UNIQUE, "scope" varchar(20) NOT NULL, "created" datetime NOT NULL, "expires" datetime NOT NULL, "revoked" bool NOT NULL, "user_id" integer NOT NULL REFERENCES "auth_user" ("id") DEFERRABLE INITIALLY DEFERRED, "allowed_ips" text NOT NULL CHECK ((JSON_VALID("allowed_ips") OR "allowed_ips" IS NULL)), "allowed_origins" text NOT NULL CHECK ((JSON_VALID("allowed_origins") OR "allowed_origins" IS NULL)));
INSERT INTO "new__hub_apikey" ("id", "name", "prefix", "digest", "scope", "created", "expires", "revoked", "user_id", "allowed_ips", "allowed_origins") SELECT "id", "name", "prefix", "digest", "scope", "created", "expires", "revoked", "user_id", "allowed_ips", '[]' FROM "hub_apikey";
DROP TABLE "hub_apikey";
ALTER TABLE "new__hub_apikey" RENAME TO "hub_apikey";
CREATE INDEX "hub_apikey_user_id_1da647c8" ON "hub_apikey" ("user_id");
--
-- Add field environment to apikey
--
CREATE TABLE "new__hub_apikey" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "name" varchar(80) NOT NULL, "prefix" varchar(30) NOT NULL, "digest" varchar(64) NOT NULL UNIQUE, "scope" varchar(20) NOT NULL, "created" datetime NOT NULL, "expires" datetime NOT NULL, "revoked" bool NOT NULL, "user_id" integer NOT NULL REFERENCES "auth_user" ("id") DEFERRABLE INITIALLY DEFERRED, "allowed_ips" text NOT NULL CHECK ((JSON_VALID("allowed_ips") OR "allowed_ips" IS NULL)), "allowed_origins" text NOT NULL CHECK ((JSON_VALID("allowed_origins") OR "allowed_origins" IS NULL)), "environment" varchar(10) NOT NULL);
INSERT INTO "new__hub_apikey" ("id", "name", "prefix", "digest", "scope", "created", "expires", "revoked", "user_id", "allowed_ips", "allowed_origins", "environment") SELECT "id", "name", "prefix", "digest", "scope", "created", "expires", "revoked", "user_id", "allowed_ips", "allowed_origins", 'test' FROM "hub_apikey";
DROP TABLE "hub_apikey";
ALTER TABLE "new__hub_apikey" RENAME TO "hub_apikey";
CREATE INDEX "hub_apikey_user_id_1da647c8" ON "hub_apikey" ("user_id");
--
-- Add field body to savedrequest
--
CREATE TABLE "new__hub_savedrequest" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "name" varchar(100) NOT NULL, "path" varchar(240) NOT NULL, "created" datetime NOT NULL, "user_id" integer NOT NULL REFERENCES "auth_user" ("id") DEFERRABLE INITIALLY DEFERRED, "body" text NOT NULL CHECK ((JSON_VALID("body") OR "body" IS NULL)));
INSERT INTO "new__hub_savedrequest" ("id", "name", "path", "created", "user_id", "body") SELECT "id", "name", "path", "created", "user_id", '{}' FROM "hub_savedrequest";
DROP TABLE "hub_savedrequest";
ALTER TABLE "new__hub_savedrequest" RENAME TO "hub_savedrequest";
CREATE INDEX "hub_savedrequest_user_id_38ab28f8" ON "hub_savedrequest" ("user_id");
--
-- Add field method to savedrequest
--
CREATE TABLE "new__hub_savedrequest" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "name" varchar(100) NOT NULL, "path" varchar(240) NOT NULL, "created" datetime NOT NULL, "user_id" integer NOT NULL REFERENCES "auth_user" ("id") DEFERRABLE INITIALLY DEFERRED, "body" text NOT NULL CHECK ((JSON_VALID("body") OR "body" IS NULL)), "method" varchar(10) NOT NULL);
INSERT INTO "new__hub_savedrequest" ("id", "name", "path", "created", "user_id", "body", "method") SELECT "id", "name", "path", "created", "user_id", "body", 'GET' FROM "hub_savedrequest";
DROP TABLE "hub_savedrequest";
ALTER TABLE "new__hub_savedrequest" RENAME TO "hub_savedrequest";
CREATE INDEX "hub_savedrequest_user_id_38ab28f8" ON "hub_savedrequest" ("user_id");
--
-- Add field query to savedrequest
--
CREATE TABLE "new__hub_savedrequest" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "name" varchar(100) NOT NULL, "path" varchar(240) NOT NULL, "created" datetime NOT NULL, "user_id" integer NOT NULL REFERENCES "auth_user" ("id") DEFERRABLE INITIALLY DEFERRED, "body" text NOT NULL CHECK ((JSON_VALID("body") OR "body" IS NULL)), "method" varchar(10) NOT NULL, "query" text NOT NULL CHECK ((JSON_VALID("query") OR "query" IS NULL)));
INSERT INTO "new__hub_savedrequest" ("id", "name", "path", "created", "user_id", "body", "method", "query") SELECT "id", "name", "path", "created", "user_id", "body", "method", '{}' FROM "hub_savedrequest";
DROP TABLE "hub_savedrequest";
ALTER TABLE "new__hub_savedrequest" RENAME TO "hub_savedrequest";
CREATE INDEX "hub_savedrequest_user_id_38ab28f8" ON "hub_savedrequest" ("user_id");
--
-- Alter field status on api
--
-- (no-op)
--
-- Create model Collection
--
CREATE TABLE "hub_collection" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "name" varchar(100) NOT NULL, "created" datetime NOT NULL, "user_id" integer NOT NULL REFERENCES "auth_user" ("id") DEFERRABLE INITIALLY DEFERRED);
--
-- Add field collection to savedrequest
--
ALTER TABLE "hub_savedrequest" ADD COLUMN "collection_id" bigint NULL REFERENCES "hub_collection" ("id") DEFERRABLE INITIALLY DEFERRED;
--
-- Create model Incident
--
CREATE TABLE "hub_incident" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "title" varchar(160) NOT NULL, "message" text NOT NULL, "resolved" bool NOT NULL, "created" datetime NOT NULL, "updated" datetime NOT NULL, "api_id" bigint NOT NULL REFERENCES "hub_api" ("id") DEFERRABLE INITIALLY DEFERRED);
--
-- Create model MonitorCheck
--
CREATE TABLE "hub_monitorcheck" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "success" bool NOT NULL, "status_code" integer unsigned NOT NULL CHECK ("status_code" >= 0), "latency_ms" real NOT NULL, "kind" varchar(30) NOT NULL, "error" varchar(100) NOT NULL, "created" datetime NOT NULL, "api_id" bigint NOT NULL REFERENCES "hub_api" ("id") DEFERRABLE INITIALLY DEFERRED);
--
-- Create model QuotaBucket
--
CREATE TABLE "hub_quotabucket" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "identity" varchar(180) NOT NULL, "window" bigint NOT NULL, "count" integer unsigned NOT NULL CHECK ("count" >= 0), CONSTRAINT "quota_unique" UNIQUE ("identity", "window"));
--
-- Create model Webhook
--
CREATE TABLE "hub_webhook" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "name" varchar(100) NOT NULL, "url" varchar(500) NOT NULL, "events" text NOT NULL CHECK ((JSON_VALID("events") OR "events" IS NULL)), "enabled" bool NOT NULL, "secret_version" varchar(40) NOT NULL, "created" datetime NOT NULL, "user_id" integer NOT NULL REFERENCES "auth_user" ("id") DEFERRABLE INITIALLY DEFERRED);
--
-- Create model Delivery
--
CREATE TABLE "hub_delivery" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "event" varchar(80) NOT NULL, "payload" text NOT NULL CHECK ((JSON_VALID("payload") OR "payload" IS NULL)), "status" varchar(20) NOT NULL, "attempts" integer unsigned NOT NULL CHECK ("attempts" >= 0), "response_code" integer unsigned NOT NULL CHECK ("response_code" >= 0), "error" varchar(100) NOT NULL, "next_attempt" datetime NOT NULL, "created" datetime NOT NULL, "webhook_id" bigint NOT NULL REFERENCES "hub_webhook" ("id") DEFERRABLE INITIALLY DEFERRED);
--
-- Create model Endpoint
--
CREATE TABLE "hub_endpoint" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "method" varchar(10) NOT NULL, "path" varchar(240) NOT NULL, "summary" varchar(200) NOT NULL, "parameters" text NOT NULL CHECK ((JSON_VALID("parameters") OR "parameters" IS NULL)), "request_schema" text NOT NULL CHECK ((JSON_VALID("request_schema") OR "request_schema" IS NULL)), "response_example" text NOT NULL CHECK ((JSON_VALID("response_example") OR "response_example" IS NULL)), "api_id" bigint NOT NULL REFERENCES "hub_api" ("id") DEFERRABLE INITIALLY DEFERRED, CONSTRAINT "endpoint_unique" UNIQUE ("api_id", "method", "path"));
CREATE INDEX "hub_collection_user_id_c5abc442" ON "hub_collection" ("user_id");
CREATE INDEX "hub_savedrequest_collection_id_98bbf8a0" ON "hub_savedrequest" ("collection_id");
CREATE INDEX "hub_incident_api_id_6499cbd3" ON "hub_incident" ("api_id");
CREATE INDEX "hub_monitorcheck_created_974c2599" ON "hub_monitorcheck" ("created");
CREATE INDEX "hub_monitorcheck_api_id_fcdda91a" ON "hub_monitorcheck" ("api_id");
CREATE INDEX "hub_webhook_user_id_4fbb4e0a" ON "hub_webhook" ("user_id");
CREATE INDEX "hub_delivery_webhook_id_2f79329c" ON "hub_delivery" ("webhook_id");
CREATE INDEX "hub_endpoint_api_id_71e68131" ON "hub_endpoint" ("api_id");

-- sessions.0001_initial
--
-- Create model Session
--
CREATE TABLE "django_session" ("session_key" varchar(40) NOT NULL PRIMARY KEY, "session_data" text NOT NULL, "expire_date" datetime NOT NULL);
CREATE INDEX "django_session_expire_date_a5c62663" ON "django_session" ("expire_date");
