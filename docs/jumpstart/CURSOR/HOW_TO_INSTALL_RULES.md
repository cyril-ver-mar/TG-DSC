# Installing Cursor rules from this kit

1. Complete `DEPLOY_CHECKLIST.md` section H.  
2. Copy accepted files into the new project:

```bash
mkdir -p .cursor/rules
cp docs/jumpstart/CURSOR/rules/architecture.mdc .cursor/rules/
cp docs/jumpstart/CURSOR/rules/code-complete.mdc .cursor/rules/
cp docs/jumpstart/CURSOR/rules/oop-streamlit.mdc .cursor/rules/
cp docs/jumpstart/CURSOR/rules/data-protection.mdc .cursor/rules/
cp docs/jumpstart/CURSOR/rules/project-decisions.mdc .cursor/rules/
# optional:
# cp .../living-instruction-doc.mdc .cursor/rules/
# cp .../builds-deferred.EXAMPLE.mdc .cursor/rules/builds-deferred.mdc
# cp .../chemistry.EXAMPLE.mdc .cursor/rules/chemistry.mdc   # only if chem
# cp .../scientific-plots.EXAMPLE.mdc .cursor/rules/scientific-plots.mdc  # if C6 / G4
```

3. Edit frontmatter / paths if the kit lives somewhere other than `docs/jumpstart/`.  
4. Keep rules short; link to playbooks for detail.
