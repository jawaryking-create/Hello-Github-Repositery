# IComeToPEH — security-first upgrade

This update keeps the existing frontend and course/question workflows, while replacing hard-coded login credentials and the shared admin code with database-backed password hashes and an administrator role.

## What changed in this delivery

- Removed hard-coded account passwords and the hard-coded admin code from the server.
- Added a `users` table and one-time administrator bootstrap through environment variables.
- Passwords are stored with Werkzeug's password hashing.
- Added login/admin-login rate limits.
- Added CSRF tokens for state-changing API requests.
- Hardened session cookie settings; HTTPS-only cookies activate in production.
- Enabled SQLite foreign keys on every connection, so deleting a course cascades to its questions.
- Added PostgreSQL support through `DATABASE_URL` for a hosted cloud database.
- Added question attachments: multiple images, videos, PDF, DOCX and TXT files.
- Added authenticated media delivery, admin-only upload/removal, size/type limits, and attachment cleanup when a question/course is deleted.
- Added optional S3-compatible object storage for persistent media on cloud hosting.
- Added `/health` for deployment health checks and initialized tables for WSGI hosting.
- Preserved existing course, question, settings and frontend files where practical.

## Important compatibility note

The ZIP contained two fixed login accounts and a fixed admin code in source code. Those credentials have deliberately **not** been copied into the upgraded project. Create a new administrator using `.env` instead. Existing SQLite course/question/settings data remains in `database/icometopeh.db` if you copy that database file into this project before first start. The old fixed accounts will not automatically become accounts in the new `users` table.

## Windows setup (VS Code / PowerShell)

1. Extract the ZIP.
2. Open the `My PEH  Course` folder in VS Code.
3. Create a virtual environment:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

4. Install packages:

   ```powershell
   pip install -r requirements.txt
   ```

5. Copy `.env.example` to `.env`:

   ```powershell
   Copy-Item .env.example .env
   ```

6. Edit `.env`. Set a long random `SECRET_KEY`, your admin email, and a unique admin password of at least 12 characters. Do not send these secrets to anyone.
7. If you have your old `database\icometopeh.db`, copy it into the new `database` folder **before** running the server. Back it up first.
8. Start the app:

   ```powershell
   py backend\python\server.py
   ```

9. Open `http://127.0.0.1:5000`. Sign in using the bootstrap admin email/password. The admin account can manage courses immediately.

## Preserve your old data safely

- Make a separate copy of the old `database\icometopeh.db`.
- Put the copy in the upgraded project's `database` folder with the same name.
- Start the upgraded app once. It adds the new `users` table without deleting the existing course/question/settings tables.
- If the previous database was never created or contains no data, the new app creates the tables.
- Existing courses/questions remain in place; the new `question_media` table is added without deleting them.
- Do not run destructive SQL or delete the old database during migration.

## Cloud PostgreSQL setup

The code is cloud-database ready, but it is not connected to a cloud account automatically. Create a PostgreSQL database with a provider (for example Supabase or Neon) and set its connection string as `DATABASE_URL` in the hosting provider's secret/environment settings. Do not paste the connection string into frontend JavaScript or commit it to Git.

For persistent uploaded media on hosted deployments, configure an S3-compatible object storage bucket and set `S3_ENDPOINT_URL`, `S3_BUCKET`, `S3_ACCESS_KEY_ID`, `S3_SECRET_ACCESS_KEY`, and `S3_REGION` in the hosting dashboard. Without these settings, uploads use the local `uploads/` folder, which may be temporary on some hosting providers.

For PostgreSQL:
1. Create a PostgreSQL database with SSL enabled.
2. Copy its connection string from the provider.
3. Set `DATABASE_URL` in the hosting dashboard.
4. Set `FLASK_ENV=production`.
5. Set `SECRET_KEY` to a fresh random value (32+ characters).
6. Set `BOOTSTRAP_ADMIN_EMAIL` and `BOOTSTRAP_ADMIN_PASSWORD`.
7. Set `RATELIMIT_STORAGE_URI` to a Redis URL for multi-worker production.
8. Deploy with the start command:

   ```bash
   gunicorn --bind 0.0.0.0:$PORT backend.python.server:app
   ```

9. Check `https://YOUR-DOMAIN/health`.

The provider-specific steps differ; do not publish the database URL, password, or secret key.

## Data migration warning

This version creates the cloud PostgreSQL tables but does not automatically copy the contents of an existing SQLite database to PostgreSQL. Keep your old SQLite database untouched. A separate verified migration/export/import step is required before switching production users to the cloud database.

## Current delivery scope

This is the security and cloud-database foundation (the first milestone), not all 30 planned product features. Learning progress, bookmarks, quizzes, certificates, analytics, notifications, uploads, user self-registration, and automated cloud backups still need their own implementation and tests. Do not treat a successful local launch as proof that a production deployment is fully secure.

## Add a second student account

Run `py create_user.py` from the project root. Enter the email and a new password of at least 12 characters when prompted. The password is entered privately and stored as a password hash. The `.env` bootstrap account remains the administrator.

## Question images, videos and documents

While signed in as an administrator, open a course, choose **Add Question** or **Edit**, select multiple files in the attachment picker, and save. Supported extensions are PNG, JPG/JPEG, GIF, WEBP, MP4, WEBM, OGG, PDF, DOCX and TXT. Each file is limited to 25 MB and up to 10 files can be selected in one upload. Students must be logged in to view/download course attachments.

## Responsive access

The interface uses responsive layouts for both desktop/laptop and mobile browsers. Deploy the same application to one HTTPS domain; users can open that URL from either device.

## Testing note

Run `py -m py_compile backend\python\server.py create_user.py` after installation. Then test login, course creation, question editing, file upload/playback/download, and deletion on a staging database before moving real users to production. A successful local start is not proof that cloud hosting, PostgreSQL, or object storage credentials are configured correctly.


## Public accounts, admin deletion confirmation, and alarms
- Visitors can create their own student account from the Login page. Passwords must be at least 12 characters and are stored as password hashes.
- Only the bootstrap administrator can access the Admin Panel and view registered user email addresses. Student accounts cannot edit courses, questions, site settings, or users.
- Set `DELETE_CONFIRMATION_CODE` in your private `.env` file. The server checks this value for course and question deletion. Never place this code in frontend JavaScript or publish `.env`. The code supplied in a chat should be replaced with a unique private value before public deployment.
- The dashboard clock uses the visitor's device local time. The browser alarm can play a chosen local audio file and show a notification while the website tab remains open. It does not run after the browser is closed, and uploaded audio is not sent to the server.
- A public shareable website link requires deployment to a hosting provider and a persistent PostgreSQL database for multi-user use. Configure S3-compatible storage for persistent uploaded course media on hosts with ephemeral disks.
