# Contributing

Contributions, script requests, and problem reports are welcome.

## Contributing a script

1. Choose the database and task folder that best fits your script.
2. Copy the [SQL header template](SQL_HEADER_TEMPLATE.md) into the top of the script and complete every field.
3. Label the script **Read-only** if it only reads data or **Makes changes** if it changes data, schema, configuration, or other state. Describe permissions, risks, and any impact even for read-only scripts.
4. Test in a non-production environment on the versions you list. Include setup, usage, and expected output in the header without sensitive data.
5. Open a pull request describing the change and how you tested it.

Review scripts and their risks before running them, especially in production. Do not include credentials, private data, or sensitive server details in contributions or reports.
