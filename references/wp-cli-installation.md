# WP-CLI Installation Guidance

The cron job for the midday report attempted to run `wp-post`, but the system reported:
```
/usr/bin/bash: line 3: wp-post: command not found
```

`wp-post` is **not** a built‑in shell command; it is a helper script that ships with the **WordPress Command Line Interface (WP‑CLI)**. To make the publishing workflow work you need to:

1. **Install WP‑CLI** on the machine that runs the cron jobs (your Arch Linux host).
   ```bash
   # Download the wp-cli.phar
   curl -O https://raw.githubusercontent.com/wp-cli/builds/gh-pages/phar/wp-cli.phar

   # Verify its checksum (optional but recommended)
   curl -O https://raw.githubusercontent.com/wp-cli/builds/gh-pages/phar/wp-cli.phar.sha256
   sha256sum -c wp-cli.phar.sha256

   # Make it executable and move it into your PATH
   chmod +x wp-cli.phar
   sudo mv wp-cli.phar /usr/local/bin/wp
   ```

2. **Create a thin wrapper script** named `wp-post` that matches the expectations of the existing `publish_wechat.py` script. Create the script in a directory that is already on the `$PATH` (e.g., `~/.local/bin`).
   ```bash
   cat > ~/.local/bin/wp-post <<'EOF'
   #!/usr/bin/env bash
   # Simple wrapper around wp post create
   # Usage: wp-post "Title" /path/to/file.html [publish|draft] "Category"

   TITLE="$1"
   FILE="$2"
   STATUS="${3:-draft}"
   CATEGORY="$4"

   # Ensure the file exists
   if [[ ! -f "$FILE" ]]; then
     echo "Error: content file $FILE not found"
     exit 1
   fi

   # Call WP‑CLI. Adjust the `--path` argument to point at your WordPress installation.
   wp post create "$FILE" \
       --post_title="$TITLE" \
       --post_status="$STATUS" \
       --post_category="$CATEGORY" \
       --porcelain
   EOF
   chmod +x ~/.local/bin/wp-post
   ```

   *Replace `--path=/path/to/wordpress` if your WordPress installation is not in the default location.*

3. **Verify the wrapper works**.
   ```bash
   wp-post "Test Title" /tmp/test.html draft "AI学习"
   ```
   The command should output the newly created post ID.

4. **Add the directory to the cron environment** (the cron daemon may use a minimal `$PATH`).
   ```bash
   # Edit the user's crontab
   crontab -e
   # At the top add:
   PATH=$PATH:/home/climbing/.local/bin
   ```

5. **Retest the midday report cron job**.
   ```bash
   hermes cron run e0efa65f8b19
   ```
   The logs should now show a successful call to `wp-post`.

### Why this reference is needed
- The original skill documentation only mentions the high‑level steps for publishing to WordPress but assumes `wp-post` is already available.
- In practice the missing command caused the cron job to stop after generating the article, leaving no output file and no draft created.
- Adding this reference makes the skill self‑contained and future‑proof: any new environment or a fresh machine will have clear installation steps.

---

**Tip:** After installing WP‑CLI you can also run `wp --info` to confirm the version and that the binary is reachable from the shell used by the cron daemon.
