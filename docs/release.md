# Release candidate checklist

1. Confirm the intended owner, repository name, authority to distribute, MIT attribution and private reporting channel. Review the full contents including history before making anything public.
2. Verify the selected compiler and generated pin are available on a clean runner. Run the tests and inspect the generated sample. Confirm a bad fixture fails for the intended reason.
3. Review RELEASE_FILES against the candidate tree. Run `python3 tools/package.py` twice. Compare checksums and extract into a new directory. Repeat the tests inside the extraction.
4. Review hosted merge protection, minimum permissions and independent evaluation of the exact PR revision. Record anything unavailable.
5. Publish only the reviewed revision and archive after explicit approval. Record the tag, source revision and checksum. Checksum equality alone does not authenticate authorship.

The archive includes a single ares/ directory and excludes Git history. Its content comes from the listed working files. Rebuild after any edit.
