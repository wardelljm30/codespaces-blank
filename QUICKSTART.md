# Quick Start Guide

## Get Started in 5 Minutes

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Run the Application
```bash
streamlit run mapping_rules.py
```

The app will open at `http://localhost:8501`

### Step 3: Try the Sample Rules

Sample rules are pre-loaded in `mapping_rules.json`. Navigate to **🎯 Apply Rules** and:

1. Enter a test account number: `ACC123456`
2. Select the first rule: **"Convert ACC to ACCOUNT Prefix"**
3. Click the input field to see it transform to: `ACCOUNT123456`

### Step 4: Try Batch Processing

1. Go to **🎯 Apply Rules**
2. Select **"Batch Upload (CSV)"**
3. Upload the included `sample_accounts.csv` file
4. Select one or more rules
5. Download the results

### Step 5: Create Your Own Rule

1. Go to **📋 Rule Builder**
2. Create a new rule:
   - **Name**: "Add Suffix"
   - **Type**: Custom
   - **Expression**: `account_number + '-NEW'`
   - **Test**: `ACC123456` should become `ACC123456-NEW`
3. Save and apply!

## Common Rule Examples

### Example 1: Regex - Extract and Reformat
```
Type: Regex
Pattern: ^(\w)(\w)(\d+)$
Replacement: \3-\1\2
Before: ACE12345
After: 12345-AC
```

### Example 2: Prefix Replacement
```
Type: Prefix Replace
Pattern: OLD-
Replacement: NEW-
Before: OLD-ACC-001
After: NEW-ACC-001
```

### Example 3: Custom - Add Timestamp
```
Type: Custom
Expression: account_number + '-2024'
Before: ACC123456
After: ACC123456-2024
```

## File Structure

```
.
├── mapping_rules.py          # Main application
├── mapping_rules.json        # Saved rules (auto-created)
├── requirements.txt          # Python dependencies
├── sample_accounts.csv       # Sample data for testing
├── README.md                 # Full documentation
└── QUICKSTART.md            # This file
```

## Next Steps

1. **Read [README.md](README.md)** for full documentation
2. **Explore rule types** - Try all 4 rule types
3. **Create your rules** - Add rules for your specific use case
4. **Process data** - Use batch mode for multiple accounts
5. **Backup rules** - Export rules regularly

## Tips

- Always use the preview feature before saving rules
- Test with sample data first
- Use clear, descriptive rule names
- Export rules regularly for backup
- Disable rules before deleting to verify impact

## Help & Issues

- Check the README.md for detailed documentation
- Test regex patterns in an online regex tester
- Verify CSV files are properly formatted (UTF-8, comma-separated)
- Ensure Python expressions use valid syntax

Enjoy your account mapping rules application! 🎉
