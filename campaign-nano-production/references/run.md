# Antigravity CLI take

Use the user's selected tool when available. Check current flags locally. This is the print-mode invocation pattern from the studio run. It runs one generation and consumes the configured service quota. Keep prompts short enough to pass as one argument. Use an unused working directory and a fresh take ID. The provider may save assets in its own artifact directory. Log files can contain local paths, account information and signed URLs. Keep them private.

```bash
set -eu
set -C
test -f master.jpg
test -s shot.txt
test ! -e take.log
test ! -e take.jsonl
test ! -e take.err
input="$(pwd)/master.jpg"
brief="$(cat shot.txt)"
agy --disable-slash-commands --output-format stream-json \
  --log-file "$(pwd)/take.log" \
  -p "Produce exactly one original campaign photograph using Antigravity's built-in Nano Banana 3 image-generator. Use the image tool once. Pass $input to the image generator as an actual reference via ImagePaths. Use portrait 3:4 if supported. Use only the image tool. No other APIs, commands or file operations. Return the saved absolute path and exact image-model ID only if the tool exposes it. Report any failure without substituting another model.
$brief" > take.jsonl 2> take.err
```

If a particular supported conversation model is useful, pass its actual identifier to the conversation model flag. A default image service can change independently of this flag. Human review of the machine-readable image call, the tool result and the image file is essential.

## Evidence ladder

1. Use an explicit image model field when the service returns one. A routing error mentioning a model establishes the attempted route for that request. A typed prompt is just a request. The [Antigravity release announcement](https://antigravity.google/blog/nano-banana-3/) explains the built-in generation path.
2. For CLI versions that emit a nested image tool event, inspect the tool name, reference path list and aspect ratio for the current job. Do not copy unrelated diagnostic content into a delivery. Store only the relevant mapping.
3. A final response without an image needs reconciliation. Keep the session ID, check the specific job artifact directory, and look for a complete image created by this call. Never take the newest image from a global directory.
4. Open the bytes using an image decoder, preserve their original extension, and compare with the master. A matching file hash means a duplicate. A different hash alone does not prove a distinct photograph.
5. In this run the built-in path returned 864 by 1152 JPEG frames. The route reported a capacity failure naming `gemini-nano-banana-3`. A 4:5 setting was not offered at the time. The actual output dimensions take precedence over any number requested in the text.

## Failure decisions

| Evidence | Next action |
|---|---|
| Tool still active, missing terminal result | Keep the same handle. Check again before resubmitting. |
| Complete image on disk, later message delayed | Verify origin, avoid a duplicate request and reconcile the pending conversation. |
| Final 503 without output | Retry the same shot after a delay, with a bounded number of increasingly spaced attempts. |
| Final quota 429 with reset | Record the error time and duration. Stop other new jobs in this quota window. After reset try one missing shot first. |
| Final 429 without reset or another error | Read the failure. Do not assume every error is a five-hour wait. |
| Image succeeded but look drifted | Use the original master again, adjust only the conflicting instruction, assign a new version. |
