# One exposure, then one verified upscale

Run the examples from the package root. Keep the shoot in a separate directory. The helper uses the route and portrait dimensions tested in this production. Confirm [model support](https://aistudio.google.com/docs/image-generation) and [current pricing](https://aistudio.google.com/docs/pricing) before authorizing a large batch. This tool has no automatic fallback.

## Set up the scene

The example below uses a previously reviewed master as shot 01. Place the approved portrait at `run/master.jpg`. Use the correct file extension for the actual encoding. For a new master, use the shoot command first with the supplied portrait and a separate hero brief. Review it before assigning the master role. Store the original unmodified. Put one series in each run directory.

```bash
mkdir -p run/2K
cp -n run/master.jpg run/2K/01.jpg
cp -n campaign-studio/references/luneor.json run/look.json
python3 campaign-continuity/scripts/briefs.py run/look.json run/briefs
python3 campaign-gemini-upscale/scripts/gemini.py shoot run 02 \
  --source run/master.jpg --brief run/briefs/02.txt
```

This prints the planned configuration and file hashes locally. Read the brief too. The above command never sends the photo. To send one paid request, use the same command with `--execute` after making the approved project's key available through the GEMINI_API_KEY environment variable in a private process. Keep credentials in a secret manager or an echo-free prompt. Repeat --source only for a deliberate second reference. Establish the role of each source in the brief.

An example of a hidden prompt in a local zsh shell follows. Run this only for an approved live request. Do not paste the secret into a chat or a terminal command.

```zsh
(
  read -rs 'GEMINI_API_KEY?Google AI Studio key (hidden) '
  export GEMINI_API_KEY
  python3 campaign-gemini-upscale/scripts/gemini.py shoot run 02 \
    --source run/master.jpg --brief run/briefs/02.txt --execute
)
```

## Review and upscale

```bash
python3 campaign-selects/scripts/review.py run/2K run/review --anchor 01.jpg
```

Open run/review/review.html locally. Inspect each photo against the master. Export the decisions using the button. Save the file as run/selection.json. A changed or unselected file fails the check. Keep corrected takes under a new ID, such as 02b. Use the same ID for the corresponding upscale. The command below assumes that 02.jpg was selected.

```bash
python3 campaign-gemini-upscale/scripts/gemini.py upscale run 02 \
  --source run/2K/02.jpg --reviews run/selection.json
```

Supply credentials privately as above and add --execute only for an authorized live upscale. The request sends the exact original as the sole input. In this campaign, `imageSize=2K` returned 1752 × 2336 and `task=UPSCALE` with `imageSize=8K` returned 7008 × 9344. The helper verifies the decoded file and dimensions, checks the source hash and saves a separate receipt under run/receipts. It does not judge composition or fidelity. Inspect the high-resolution result yourself.

## Failure handling

| Signal | Action |
|---|---|
| 402 | Stop the project. The helper writes run/billing-stop. Resume only after funding is confirmed, remove this marker and test one missing job. |
| 429 | Check the actual limit and reported reset before trying one missing shot. Do not assume the CLI and API share the same quota. |
| 400, 401, 403, 404 | Check request fields, credentials, permission and model availability. Never print the key. |
| Interrupted upload, timeout, 5xx or empty image | Keep the .pending record. Determine whether the operation completed before removing it or reissuing it. Avoid duplicate charges. |
| Incorrect dimensions | Check quarantine and the receipt. Preserve the source resolution honestly. |
| New pose with a different hairstyle | Reject it. Start from the approved master and give explicit frame directions for the visible ear and nose. |

The helper operates one take at a time. Do not point simultaneous workers at a shared folder. Keep receipts private. A successful response confirms delivery of bytes. Verify the creative brief independently.
