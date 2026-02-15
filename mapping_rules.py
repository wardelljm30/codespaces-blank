import streamlit as st
import json
import os
from datetime import datetime
from pathlib import Path
import re
import pandas as pd

# Configuration
RULES_FILE = "mapping_rules.json"


class AccountMappingRule:
    """Represents a single account mapping rule"""
    
    def __init__(self, rule_id, name, description, rule_type, pattern, replacement, enabled=True):
        self.rule_id = rule_id
        self.name = name
        self.description = description
        self.rule_type = rule_type  # 'regex', 'prefix_replace', 'suffix_replace', 'custom'
        self.pattern = pattern
        self.replacement = replacement
        self.enabled = enabled
        self.created_at = datetime.now().isoformat()
    
    def apply(self, account_number):
        """Apply the rule to an account number"""
        if not self.enabled:
            return account_number
        
        try:
            if self.rule_type == 'regex':
                return re.sub(self.pattern, self.replacement, str(account_number))
            elif self.rule_type == 'prefix_replace':
                if str(account_number).startswith(self.pattern):
                    return self.replacement + str(account_number)[len(self.pattern):]
                return account_number
            elif self.rule_type == 'suffix_replace':
                if str(account_number).endswith(self.pattern):
                    return str(account_number)[:-len(self.pattern)] + self.replacement
                return account_number
            elif self.rule_type == 'custom':
                # For custom rules, use eval with safe context
                safe_dict = {'account_number': str(account_number), 're': re}
                return str(eval(self.replacement, {"__builtins__": {}}, safe_dict))
        except Exception as e:
            st.error(f"Error applying rule '{self.name}': {str(e)}")
            return account_number
        
        return account_number
    
    def to_dict(self):
        return {
            'rule_id': self.rule_id,
            'name': self.name,
            'description': self.description,
            'rule_type': self.rule_type,
            'pattern': self.pattern,
            'replacement': self.replacement,
            'enabled': self.enabled,
            'created_at': self.created_at
        }
    
    @classmethod
    def from_dict(cls, data):
        rule = cls(
            data['rule_id'],
            data['name'],
            data['description'],
            data['rule_type'],
            data['pattern'],
            data['replacement'],
            data.get('enabled', True)
        )
        rule.created_at = data.get('created_at')
        return rule


class RuleManager:
    """Manages rule persistence and application"""
    
    def __init__(self, file_path=RULES_FILE):
        self.file_path = file_path
        self.rules = self._load_rules()
    
    def _load_rules(self):
        """Load rules from JSON file"""
        if os.path.exists(self.file_path):
            try:
                with open(self.file_path, 'r') as f:
                    data = json.load(f)
                    return [AccountMappingRule.from_dict(rule) for rule in data]
            except Exception as e:
                st.warning(f"Error loading rules: {str(e)}")
                return []
        return []
    
    def _save_rules(self):
        """Save rules to JSON file"""
        try:
            with open(self.file_path, 'w') as f:
                json.dump([rule.to_dict() for rule in self.rules], f, indent=2)
            st.success("Rules saved successfully!")
        except Exception as e:
            st.error(f"Error saving rules: {str(e)}")
    
    def add_rule(self, name, description, rule_type, pattern, replacement):
        """Add a new rule"""
        rule_id = f"rule_{datetime.now().strftime('%Y%m%d%H%M%S')}"
        rule = AccountMappingRule(rule_id, name, description, rule_type, pattern, replacement)
        self.rules.append(rule)
        self._save_rules()
        return rule_id
    
    def delete_rule(self, rule_id):
        """Delete a rule by ID"""
        self.rules = [r for r in self.rules if r.rule_id != rule_id]
        self._save_rules()
    
    def update_rule(self, rule_id, name, description, rule_type, pattern, replacement, enabled):
        """Update an existing rule"""
        for rule in self.rules:
            if rule.rule_id == rule_id:
                rule.name = name
                rule.description = description
                rule.rule_type = rule_type
                rule.pattern = pattern
                rule.replacement = replacement
                rule.enabled = enabled
                self._save_rules()
                return True
        return False
    
    def toggle_rule(self, rule_id):
        """Toggle rule enabled/disabled status"""
        for rule in self.rules:
            if rule.rule_id == rule_id:
                rule.enabled = not rule.enabled
                self._save_rules()
                return True
        return False
    
    def apply_rules(self, account_number, rule_ids=None):
        """Apply rules to an account number"""
        result = str(account_number)
        
        for rule in self.rules:
            if rule_ids and rule.rule_id not in rule_ids:
                continue
            result = rule.apply(result)
        
        return result
    
    def get_rules(self):
        """Get all rules"""
        return self.rules


# Initialize session state
if 'rule_manager' not in st.session_state:
    st.session_state.rule_manager = RuleManager()


def show_rule_builder():
    """Display the rule builder interface"""
    st.header("📋 Create New Mapping Rule")
    
    with st.form("new_rule_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            rule_name = st.text_input("Rule Name", placeholder="e.g., Account Format Standardization")
            rule_type = st.selectbox(
                "Rule Type",
                options=['regex', 'prefix_replace', 'suffix_replace', 'custom'],
                help="""
                - **regex**: Use regular expression patterns
                - **prefix_replace**: Replace account prefix
                - **suffix_replace**: Replace account suffix
                - **custom**: Custom Python expression
                """
            )
        
        with col2:
            description = st.text_area("Description", placeholder="Describe what this rule does")
        
        st.markdown("---")
        
        # Pattern and replacement inputs based on rule type
        if rule_type == 'regex':
            pattern = st.text_input(
                "Regex Pattern",
                placeholder="e.g., ^ACC(\d+)$ to match ACC followed by digits"
            )
            replacement = st.text_input(
                "Replacement Pattern",
                placeholder="e.g., \\1 to use first captured group"
            )
            example = st.text_input("Test Account Number", placeholder="123")
            if example and pattern:
                try:
                    result = re.sub(pattern, replacement, example)
                    st.info(f"Preview: `{example}` → `{result}`")
                except Exception as e:
                    st.error(f"Regex error: {str(e)}")
        
        elif rule_type == 'prefix_replace':
            pattern = st.text_input(
                "Prefix to Find",
                placeholder="e.g., ACC"
            )
            replacement = st.text_input(
                "Replacement Prefix",
                placeholder="e.g., ACCOUNT"
            )
            example = st.text_input("Test Account Number", placeholder="ACC123456")
            if example and pattern:
                if example.startswith(pattern):
                    result = replacement + example[len(pattern):]
                    st.info(f"Preview: `{example}` → `{result}`")
                else:
                    st.warning(f"'{example}' does not start with '{pattern}'")
        
        elif rule_type == 'suffix_replace':
            pattern = st.text_input(
                "Suffix to Find",
                placeholder="e.g., -USD"
            )
            replacement = st.text_input(
                "Replacement Suffix",
                placeholder="e.g., -CURR"
            )
            example = st.text_input("Test Account Number", placeholder="ACC123456-USD")
            if example and pattern:
                if example.endswith(pattern):
                    result = example[:-len(pattern)] + replacement
                    st.info(f"Preview: `{example}` → `{result}`")
                else:
                    st.warning(f"'{example}' does not end with '{pattern}'")
        
        else:  # custom
            replacement = st.text_area(
                "Python Expression",
                placeholder="e.g., account_number.upper() or 'PREFIX_' + account_number",
                height=100,
                help="Use 'account_number' variable. Available: account_number, re module"
            )
            example = st.text_input("Test Account Number", placeholder="acc123456")
            if example and replacement:
                try:
                    safe_dict = {'account_number': example, 're': re}
                    result = str(eval(replacement, {"__builtins__": {}}, safe_dict))
                    st.info(f"Preview: `{example}` → `{result}`")
                except Exception as e:
                    st.error(f"Expression error: {str(e)}")
            pattern = ""
        
        submitted = st.form_submit_button("💾 Save Rule", use_container_width=True)
        
        if submitted:
            if not rule_name or not pattern and rule_type != 'custom' or not replacement:
                st.error("Please fill in all required fields")
            else:
                st.session_state.rule_manager.add_rule(
                    rule_name,
                    description,
                    rule_type,
                    pattern,
                    replacement
                )
                st.rerun()


def show_rule_manager():
    """Display rule management interface"""
    st.header("📂 Manage Rules")
    
    rules = st.session_state.rule_manager.get_rules()
    
    if not rules:
        st.info("No rules created yet. Use the Rule Builder to create your first rule.")
        return
    
    for idx, rule in enumerate(rules):
        with st.expander(f"{'✓' if rule.enabled else '✗'} {rule.name}", expanded=False):
            col1, col2, col3 = st.columns([3, 1, 1])
            
            with col1:
                st.write(f"**Description:** {rule.description}")
                st.write(f"**Type:** `{rule.rule_type}`")
                st.write(f"**Created:** {rule.created_at}")
                
                if rule.rule_type != 'custom':
                    st.write(f"**Pattern:** `{rule.pattern}`")
                st.write(f"**Replacement:** `{rule.replacement}`")
            
            with col2:
                if st.button("🔄 Toggle", key=f"toggle_{rule.rule_id}"):
                    st.session_state.rule_manager.toggle_rule(rule.rule_id)
                    st.rerun()
            
            with col3:
                if st.button("🗑️ Delete", key=f"delete_{rule.rule_id}"):
                    st.session_state.rule_manager.delete_rule(rule.rule_id)
                    st.rerun()


def show_rule_applicator():
    """Display the rule application interface"""
    st.header("🎯 Apply Mapping Rules")
    
    rules = st.session_state.rule_manager.get_rules()
    
    if not rules:
        st.info("No rules available. Create rules in the Rule Builder first.")
        return
    
    # Rule selection
    st.subheader("Select Rules to Apply")
    selected_rules = {}
    cols = st.columns(3)
    for idx, rule in enumerate(rules):
        with cols[idx % 3]:
            selected_rules[rule.rule_id] = st.checkbox(
                f"{'✓' if rule.enabled else '(disabled)'} {rule.name}",
                value=rule.enabled,
                key=f"apply_{rule.rule_id}"
            )
    
    st.markdown("---")
    
    # Input method selection
    input_method = st.radio("How would you like to input account numbers?", ["Single Account", "Batch Upload (CSV)"])
    
    if input_method == "Single Account":
        account_number = st.text_input("Enter Account Number")
        
        if account_number:
            selected_rule_ids = [rid for rid, selected in selected_rules.items() if selected]
            result = st.session_state.rule_manager.apply_rules(account_number, selected_rule_ids)
            
            col1, col2 = st.columns(2)
            with col1:
                st.write(f"**Original:** `{account_number}`")
            with col2:
                st.write(f"**Mapped:** `{result}`")
            
            # Show rule-by-rule transformation
            if st.checkbox("Show step-by-step transformation"):
                current = str(account_number)
                st.write("**Step-by-step:**")
                st.write(f"0. Original: `{current}`")
                
                step = 1
                for rule in rules:
                    if selected_rules[rule.rule_id]:
                        current = rule.apply(current)
                        st.write(f"{step}. After '{rule.name}': `{current}`")
                        step += 1
    
    else:  # Batch upload
        uploaded_file = st.file_uploader("Upload CSV file with account numbers", type=['csv'])
        
        if uploaded_file:
            try:
                df = pd.read_csv(uploaded_file)
                
                if df.empty:
                    st.error("CSV file is empty")
                else:
                    # Assume first column contains account numbers
                    account_col = df.columns[0]
                    
                    selected_rule_ids = [rid for rid, selected in selected_rules.items() if selected]
                    
                    # Apply rules to all accounts
                    df['Mapped'] = df[account_col].apply(
                        lambda x: st.session_state.rule_manager.apply_rules(x, selected_rule_ids)
                    )
                    
                    # Display results
                    st.dataframe(df[[account_col, 'Mapped']], use_container_width=True)
                    
                    # Download results
                    csv = df.to_csv(index=False)
                    st.download_button(
                        "📥 Download Results",
                        csv,
                        "mapped_accounts.csv",
                        "text/csv"
                    )
            
            except Exception as e:
                st.error(f"Error processing CSV: {str(e)}")


def main():
    """Main application"""
    st.set_page_config(
        page_title="Account Mapping Rules",
        page_icon="🏦",
        layout="wide"
    )
    
    st.title("🏦 Account Number Mapping Rules")
    st.write("Create, manage, and apply dynamic rules to map account numbers")
    
    # Sidebar navigation
    page = st.sidebar.radio(
        "Navigation",
        ["📋 Rule Builder", "📂 Manage Rules", "🎯 Apply Rules"],
        label_visibility="collapsed"
    )
    
    st.sidebar.markdown("---")
    
    # Display rule count
    rule_count = len(st.session_state.rule_manager.get_rules())
    st.sidebar.metric("Total Rules", rule_count)
    
    # Export/Import rules
    st.sidebar.subheader("Tools")
    
    col1, col2 = st.sidebar.columns(2)
    with col1:
        if st.button("📥 Export Rules"):
            rules_json = json.dumps(
                [rule.to_dict() for rule in st.session_state.rule_manager.get_rules()],
                indent=2
            )
            st.download_button(
                "Download JSON",
                rules_json,
                "mapping_rules_export.json",
                "application/json"
            )
    
    with col2:
        imported_file = st.file_uploader("📤 Import Rules", type=['json'])
        if imported_file:
            try:
                data = json.load(imported_file)
                st.session_state.rule_manager.rules = [
                    AccountMappingRule.from_dict(rule) for rule in data
                ]
                st.session_state.rule_manager._save_rules()
                st.success("Rules imported successfully!")
                st.rerun()
            except Exception as e:
                st.error(f"Error importing rules: {str(e)}")
    
    st.sidebar.markdown("---")
    
    # Main content
    if page == "📋 Rule Builder":
        show_rule_builder()
    elif page == "📂 Manage Rules":
        show_rule_manager()
    else:
        show_rule_applicator()


if __name__ == "__main__":
    main()

