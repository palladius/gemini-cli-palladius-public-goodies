import os
import re
import sys
import yaml

# Requirements categorization
# MUST (Errors): valid YAML frontmatter, name, description, scalar metadata values, SKILL.md existence
# SHOULD (Warnings): kebab-case name, compatibility, metadata.version, CHANGELOG.md existence, version in CHANGELOG

def validate_skill(skill_dir):
    skill_path = os.path.join(skill_dir, 'SKILL.md')
    if not os.path.exists(skill_path):
        return [f"Missing {skill_path}"], []
    
    try:
        with open(skill_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except Exception as e:
        return [f"Error reading SKILL.md: {e}"], []
    
    # Extract frontmatter
    match = re.match(r'^---\s*\n(.*?)\n---\s*(?:\n|$)', content, re.DOTALL)
    if not match:
        return ["Missing or invalid frontmatter"], []
    
    frontmatter_text = match.group(1)
    errors = []
    warnings = []
    
    try:
        frontmatter = yaml.safe_load(frontmatter_text)
    except Exception as e:
        return [f"Error parsing YAML frontmatter: {e}"], []

    if not isinstance(frontmatter, dict):
        return ["YAML frontmatter must be a mapping/dictionary"], []

    # MUST
    if 'name' not in frontmatter or not frontmatter['name']:
        errors.append("Missing 'name'")
    elif not isinstance(frontmatter['name'], str):
        errors.append("'name' must be a string (quote values starting with '[')")
    elif not re.match(r'^[a-z0-9_-]+$', frontmatter['name']):
        warnings.append(f"Skill name '{frontmatter['name']}' should be kebab-case")

    if 'description' not in frontmatter or not frontmatter['description']:
        errors.append("Missing 'description'")
    elif not isinstance(frontmatter['description'], str):
        errors.append("'description' must be a string (quote values starting with '[')")
    else:
        # Check that 'description:' uses folded strip block scalar syntax 'description: >-'
        lines = content.splitlines()
        closing_idx = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), None)
        if closing_idx:
            fm_lines = lines[1:closing_idx]
            desc_line = next((l for l in fm_lines if re.match(r'^description\s*:', l)), None)
            if desc_line and not re.match(r'^description:\s*>-\s*$', desc_line):
                errors.append("Error: 'description' must use folded strip block scalar 'description: >-'")
    
    # SHOULD
    if 'compatibility' not in frontmatter:
        warnings.append("Missing 'compatibility'")
    
    metadata = frontmatter.get('metadata')
    version = None
    if metadata is not None and not isinstance(metadata, dict):
        errors.append("'metadata' must be a dictionary")
    elif isinstance(metadata, dict):
        for m_key, m_val in metadata.items():
            if isinstance(m_val, list):
                errors.append(f"'metadata.{m_key}' must be a scalar/string, got list (quote values starting with '[')")
        if 'version' not in metadata:
            warnings.append("Missing 'metadata.version'")
        else:
            version = str(metadata.get('version'))
    else:
        warnings.append("Missing 'metadata.version'")

    # Check for per-skill changelog (preferred: references/CHANGELOG.md + metadata.changelog)
    declared_changelog = None
    if isinstance(metadata, dict) and metadata.get('changelog'):
        declared_changelog = str(metadata.get('changelog')).strip()

    preferred_changelog = os.path.join(skill_dir, 'references', 'CHANGELOG.md')
    legacy_changelog = os.path.join(skill_dir, 'CHANGELOG.md')
    changelog_path = None

    if declared_changelog:
        candidate = os.path.join(skill_dir, declared_changelog)
        if os.path.exists(candidate):
            changelog_path = candidate
        else:
            warnings.append(
                f"Declared metadata.changelog '{declared_changelog}' not found at {candidate}"
            )
    elif os.path.exists(preferred_changelog):
        changelog_path = preferred_changelog
    elif os.path.exists(legacy_changelog):
        changelog_path = legacy_changelog
        warnings.append(
            f"Legacy root {legacy_changelog} found; move to references/CHANGELOG.md "
            f"and set metadata.changelog"
        )
    else:
        warnings.append(f"Missing {preferred_changelog}")

    if changelog_path and version:
        try:
            with open(changelog_path, 'r', encoding='utf-8') as f:
                changelog_content = f.read()
                version_pattern = rf'##\s+.*{re.escape(version)}.*'
                if not re.search(version_pattern, changelog_content):
                    warnings.append(f"Version {version} from SKILL.md not found in {changelog_path}")
        except Exception:
            warnings.append(f"Could not read {changelog_path}")
    
    return errors, warnings

def main():
    # Use command line arguments or default to current directory
    dirs_to_scan = sys.argv[1:] if len(sys.argv) > 1 else ['.']
    
    total_errors = 0
    total_warnings = 0
    
    for base_dir in dirs_to_scan:
        if not os.path.exists(base_dir):
            print(f"Path '{base_dir}' not found, skipping...")
            continue
        
        # If it's a directory, check if it's a skill or a container of skills
        if os.path.isdir(base_dir):
            # Case 1: The directory itself is a skill
            if os.path.exists(os.path.join(base_dir, 'SKILL.md')):
                errors, warnings = validate_skill(base_dir)
                if errors or warnings:
                    print(f"Skill: {base_dir}")
                    for e in errors: print(f"  [ERROR] {e}")
                    for w in warnings: print(f"  [WARN]  {w}")
                    total_errors += len(errors); total_warnings += len(warnings)
            # Case 2: It's a directory containing skills (like 'skills/')
            else:
                for item in sorted(os.listdir(base_dir)):
                    skill_dir = os.path.join(base_dir, item)
                    if os.path.isdir(skill_dir) and os.path.exists(os.path.join(skill_dir, 'SKILL.md')):
                        errors, warnings = validate_skill(skill_dir)
                        if errors or warnings:
                            print(f"Skill: {skill_dir}")
                            for e in errors: print(f"  [ERROR] {e}")
                            for w in warnings: print(f"  [WARN]  {w}")
                            total_errors += len(errors); total_warnings += len(warnings)
    
    print(f"\nFinished: {total_errors} errors, {total_warnings} warnings")
    if total_errors > 0:
        sys.exit(1)

if __name__ == '__main__':
    main()
