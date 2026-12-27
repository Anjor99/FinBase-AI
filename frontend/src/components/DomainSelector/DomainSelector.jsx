
import "./DomainSelector.css";

const DOMAINS = [
  { value: "", label: "All domains" },
  { value: "fixed_deposits", label: "Fixed Deposits" },
  { value: "payments", label: "Payments" },
  { value: "credit_cards", label: "Credit Cards" },
  { value: "savings_accounts", label: "Savings Accounts" },
  { value: "personal_loans", label: "Personal Loans" },
  { value: "kyc_security", label: "KYC & Security" },
];

function DomainSelector({ value, onChange, disabled = false }) {
  return (
    <div className="domain-selector">
      <label htmlFor="domain-select">Knowledge domain</label>

      <select
        id="domain-select"
        value={value}
        onChange={(event) => onChange(event.target.value)}
        disabled={disabled}
      >
        {DOMAINS.map((domain) => (
          <option key={domain.value} value={domain.value}>
            {domain.label}
          </option>
        ))}
      </select>
    </div>
  );
}

export default DomainSelector;
