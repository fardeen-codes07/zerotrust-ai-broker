# Deployment Notes

The local replay command runs directly in the installed broker environment. In separate PowerShell terminals, start `sentinel tools`, then start `broker/serve.py` with the documented environment variables, then run `sentinel check --broker http://127.0.0.1:8200/mcp --suite bronze`. The helper `broker/demo.py --suite bronze` performs this startup, run, evidence capture, and cleanup automatically and passed a local Bronze run.

Container build/runtime still require access to the Docker Engine named pipe. This session's Docker client received permission denied, so no claim is made for `--network none`, CPU/memory limits, container health, or env configuration.
