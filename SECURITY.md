# Security

The plugin runs inside Decky Loader and starts a screen recorder. The recorder's KMS helper
(`gsr-kms-server`) holds the `cap_sys_admin` capability so it can read the screen.

Report a security problem privately through GitHub's "Report a vulnerability" button on the Security
tab of this repository, not in a public issue.
