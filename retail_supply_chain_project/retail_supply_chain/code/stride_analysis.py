#!/usr/bin/env python3
"""
STRIDE Security Threat Analysis for Supply Chain APIs
Analyzes security threats and provides mitigation strategies
"""
import json
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime

class STRIDEThreatAnalyzer:
    """
    STRIDE Threat Model Analysis
    S - Spoofing
    T - Tampering
    R - Repudiation
    I - Information Disclosure
    D - Denial of Service
    E - Elevation of Privilege
    """
    
    def __init__(self):
        self.api_endpoints = [
            '/api/inventory/check',
            '/api/orders/create',
            '/api/products/update',
            '/api/warehouse/transfer',
            '/api/analytics/reports',
            '/api/users/authenticate',
            '/api/suppliers/data'
        ]
        
        self.threats = []
        self.mitigations = []
        
    def analyze_threats(self):
        """Comprehensive STRIDE threat analysis for each API endpoint"""
        
        threats_data = [
            # Spoofing Threats
            {
                'threat_type': 'Spoofing',
                'endpoint': '/api/users/authenticate',
                'description': 'Attacker impersonates legitimate user using stolen credentials',
                'severity': 'High',
                'likelihood': 'Medium',
                'impact': 'Critical',
                'assets_at_risk': 'User accounts, sensitive data access',
                'attack_vector': 'Credential theft via phishing, keylogging, or database breach',
                'current_controls': 'Password-based authentication',
                'mitigation': 'Implement multi-factor authentication (MFA), OAuth 2.0, JWT with short expiration',
                'residual_risk': 'Low'
            },
            {
                'threat_type': 'Spoofing',
                'endpoint': '/api/suppliers/data',
                'description': 'Attacker impersonates supplier to inject false supply chain data',
                'severity': 'High',
                'likelihood': 'Low',
                'impact': 'High',
                'assets_at_risk': 'Supplier data integrity, inventory accuracy',
                'attack_vector': 'API key theft or weak supplier authentication',
                'current_controls': 'API key authentication',
                'mitigation': 'Certificate-based mutual TLS (mTLS), IP whitelisting, API key rotation',
                'residual_risk': 'Low'
            },
            
            # Tampering Threats
            {
                'threat_type': 'Tampering',
                'endpoint': '/api/orders/create',
                'description': 'Attacker modifies order quantities or prices in transit',
                'severity': 'Critical',
                'likelihood': 'Medium',
                'impact': 'Critical',
                'assets_at_risk': 'Financial transactions, order integrity',
                'attack_vector': 'Man-in-the-middle attack, request manipulation',
                'current_controls': 'HTTPS encryption',
                'mitigation': 'Request signing with HMAC-SHA256, integrity checks, immutable audit logs',
                'residual_risk': 'Low'
            },
            {
                'threat_type': 'Tampering',
                'endpoint': '/api/products/update',
                'description': 'Unauthorized modification of product data (prices, descriptions)',
                'severity': 'High',
                'likelihood': 'Medium',
                'impact': 'High',
                'assets_at_risk': 'Product catalog integrity, pricing accuracy',
                'attack_vector': 'SQL injection, unauthorized API access',
                'current_controls': 'Role-based access control (RBAC)',
                'mitigation': 'Parameterized queries, input validation, field-level access control, versioning',
                'residual_risk': 'Low'
            },
            
            # Repudiation Threats
            {
                'threat_type': 'Repudiation',
                'endpoint': '/api/warehouse/transfer',
                'description': 'User denies initiating inventory transfer between warehouses',
                'severity': 'Medium',
                'likelihood': 'Low',
                'impact': 'Medium',
                'assets_at_risk': 'Inventory accountability, audit trail',
                'attack_vector': 'Lack of comprehensive logging',
                'current_controls': 'Basic application logs',
                'mitigation': 'Comprehensive audit logging with digital signatures, blockchain ledger, SIEM integration',
                'residual_risk': 'Very Low'
            },
            {
                'threat_type': 'Repudiation',
                'endpoint': '/api/analytics/reports',
                'description': 'Analyst denies accessing sensitive financial reports',
                'severity': 'Medium',
                'likelihood': 'Low',
                'impact': 'Medium',
                'assets_at_risk': 'Compliance, data access accountability',
                'attack_vector': 'Insufficient access logging',
                'current_controls': 'Basic access logs',
                'mitigation': 'Detailed audit trails, tamper-proof logs in AWS CloudTrail or similar',
                'residual_risk': 'Very Low'
            },
            
            # Information Disclosure Threats
            {
                'threat_type': 'Information Disclosure',
                'endpoint': '/api/inventory/check',
                'description': 'Attacker gains access to real-time inventory levels of competitors',
                'severity': 'High',
                'likelihood': 'Medium',
                'impact': 'High',
                'assets_at_risk': 'Competitive intelligence, strategic data',
                'attack_vector': 'Broken access control, API enumeration',
                'current_controls': 'Authentication required',
                'mitigation': 'Implement rate limiting, data masking, field-level encryption, least privilege access',
                'residual_risk': 'Low'
            },
            {
                'threat_type': 'Information Disclosure',
                'endpoint': '/api/suppliers/data',
                'description': 'Exposure of supplier contracts, pricing, and terms',
                'severity': 'Critical',
                'likelihood': 'Low',
                'impact': 'Critical',
                'assets_at_risk': 'Confidential business agreements, pricing strategy',
                'attack_vector': 'Insecure API endpoint, unauthorized access',
                'current_controls': 'API authentication',
                'mitigation': 'End-to-end encryption, data classification, DLP policies, VPN access only',
                'residual_risk': 'Low'
            },
            
            # Denial of Service Threats
            {
                'threat_type': 'Denial of Service',
                'endpoint': '/api/orders/create',
                'description': 'Attacker floods order creation endpoint, preventing legitimate orders',
                'severity': 'Critical',
                'likelihood': 'Medium',
                'impact': 'Critical',
                'assets_at_risk': 'Business operations, revenue, customer satisfaction',
                'attack_vector': 'DDoS attack, resource exhaustion',
                'current_controls': 'Basic rate limiting',
                'mitigation': 'Advanced rate limiting, CAPTCHA, CDN with DDoS protection, auto-scaling',
                'residual_risk': 'Medium'
            },
            {
                'threat_type': 'Denial of Service',
                'endpoint': '/api/analytics/reports',
                'description': 'Resource-intensive report queries exhaust database connections',
                'severity': 'High',
                'likelihood': 'Medium',
                'impact': 'High',
                'assets_at_risk': 'System availability, analytics capability',
                'attack_vector': 'Inefficient queries, no resource limits',
                'current_controls': 'Query timeout settings',
                'mitigation': 'Query optimization, connection pooling, async processing, result pagination',
                'residual_risk': 'Low'
            },
            
            # Elevation of Privilege Threats
            {
                'threat_type': 'Elevation of Privilege',
                'endpoint': '/api/products/update',
                'description': 'Low-privilege user gains admin access to modify critical product data',
                'severity': 'Critical',
                'likelihood': 'Low',
                'impact': 'Critical',
                'assets_at_risk': 'System integrity, data integrity, business operations',
                'attack_vector': 'Broken access control, privilege escalation vulnerability',
                'current_controls': 'Role-based access control',
                'mitigation': 'Principle of least privilege, regular permission audits, attribute-based access control (ABAC)',
                'residual_risk': 'Low'
            },
            {
                'threat_type': 'Elevation of Privilege',
                'endpoint': '/api/warehouse/transfer',
                'description': 'Warehouse staff bypasses approval workflow for large transfers',
                'severity': 'High',
                'likelihood': 'Low',
                'impact': 'High',
                'assets_at_risk': 'Inventory control, fraud prevention',
                'attack_vector': 'Workflow bypass, insufficient validation',
                'current_controls': 'Basic approval workflow',
                'mitigation': 'Multi-stage approval for high-value transfers, segregation of duties, automated alerts',
                'residual_risk': 'Low'
            }
        ]
        
        self.threats = threats_data
        return pd.DataFrame(threats_data)
    
    def create_risk_matrix(self, df):
        """Create risk assessment heat map"""
        # Convert severity to numeric
        severity_map = {'Low': 1, 'Medium': 2, 'High': 3, 'Critical': 4}
        likelihood_map = {'Low': 1, 'Medium': 2, 'High': 3}
        
        # Create risk matrix data
        matrix_data = []
        for threat_type in ['Spoofing', 'Tampering', 'Repudiation', 
                           'Information Disclosure', 'Denial of Service', 
                           'Elevation of Privilege']:
            threat_df = df[df['threat_type'] == threat_type]
            avg_severity = threat_df['severity'].map(severity_map).mean()
            avg_likelihood = threat_df['likelihood'].map(likelihood_map).mean()
            count = len(threat_df)
            matrix_data.append({
                'threat': threat_type,
                'severity': avg_severity,
                'likelihood': avg_likelihood,
                'count': count
            })
        
        matrix_df = pd.DataFrame(matrix_data)
        
        # Create visualization
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))
        
        # Risk scatter plot
        colors = sns.color_palette("RdYlGn_r", 6)
        for idx, row in matrix_df.iterrows():
            ax1.scatter(row['likelihood'], row['severity'], 
                       s=row['count']*300, alpha=0.6, 
                       color=colors[idx], edgecolors='black', linewidth=2)
            ax1.annotate(row['threat'].replace(' ', '\n'), 
                        (row['likelihood'], row['severity']),
                        ha='center', va='center', fontsize=8, fontweight='bold')
        
        ax1.set_xlabel('Likelihood', fontsize=12, fontweight='bold')
        ax1.set_ylabel('Severity', fontsize=12, fontweight='bold')
        ax1.set_title('STRIDE Threat Risk Matrix', fontsize=14, fontweight='bold')
        ax1.grid(True, alpha=0.3, linestyle='--')
        ax1.set_xlim(0.5, 3.5)
        ax1.set_ylim(0.5, 4.5)
        
        # Set custom ticks
        ax1.set_xticks([1, 2, 3])
        ax1.set_xticklabels(['Low', 'Medium', 'High'])
        ax1.set_yticks([1, 2, 3, 4])
        ax1.set_yticklabels(['Low', 'Medium', 'High', 'Critical'])
        
        # Threat count by type
        threat_counts = df['threat_type'].value_counts()
        colors_bar = sns.color_palette("viridis", len(threat_counts))
        ax2.barh(threat_counts.index, threat_counts.values, color=colors_bar)
        ax2.set_xlabel('Number of Threats', fontsize=12, fontweight='bold')
        ax2.set_title('Threat Distribution by STRIDE Category', fontsize=14, fontweight='bold')
        ax2.grid(True, alpha=0.3, axis='x')
        
        plt.tight_layout()
        plt.savefig('C:\\Users\\sudee\\OneDrive\\Desktop\\files\\retail_supply_chain_project\\retail_supply_chain\\screenshots\\stride_risk_matrix.png', dpi=300)
        print("✓ STRIDE risk matrix visualization saved")
    
    def create_mitigation_dashboard(self, df):
        """Create mitigation strategy dashboard"""
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        
        # Severity distribution
        severity_counts = df['severity'].value_counts()
        colors = ['#2ecc71', '#f39c12', '#e74c3c', '#c0392b']
        axes[0, 0].pie(severity_counts.values, labels=severity_counts.index, 
                      autopct='%1.1f%%', colors=colors, startangle=90)
        axes[0, 0].set_title('Threat Severity Distribution', fontsize=12, fontweight='bold')
        
        # Impact by endpoint
        endpoint_threats = df.groupby('endpoint').size().sort_values(ascending=True)
        axes[0, 1].barh(range(len(endpoint_threats)), endpoint_threats.values, 
                       color='coral')
        axes[0, 1].set_yticks(range(len(endpoint_threats)))
        axes[0, 1].set_yticklabels(endpoint_threats.index, fontsize=9)
        axes[0, 1].set_xlabel('Number of Threats')
        axes[0, 1].set_title('Threats by API Endpoint', fontsize=12, fontweight='bold')
        axes[0, 1].grid(True, alpha=0.3, axis='x')
        
        # Residual risk after mitigation
        residual_risk_map = {'Very Low': 1, 'Low': 2, 'Medium': 3, 'High': 4}
        df['residual_risk_numeric'] = df['residual_risk'].map(residual_risk_map)
        
        threat_types = df['threat_type'].unique()
        residual_risks = [df[df['threat_type'] == t]['residual_risk_numeric'].mean() 
                         for t in threat_types]
        
        colors_risk = ['#27ae60' if r <= 1.5 else '#f39c12' if r <= 2.5 else '#e74c3c' 
                      for r in residual_risks]
        axes[1, 0].bar(range(len(threat_types)), residual_risks, color=colors_risk)
        axes[1, 0].set_xticks(range(len(threat_types)))
        axes[1, 0].set_xticklabels([t.replace(' ', '\n') for t in threat_types], 
                                   fontsize=8, rotation=0)
        axes[1, 0].set_ylabel('Residual Risk Level')
        axes[1, 0].set_title('Residual Risk After Mitigation', fontsize=12, fontweight='bold')
        axes[1, 0].axhline(y=2, color='orange', linestyle='--', linewidth=1, alpha=0.5)
        axes[1, 0].grid(True, alpha=0.3, axis='y')
        
        # Mitigation strategy summary
        mitigation_keywords = ['MFA', 'encryption', 'logging', 'rate limiting', 
                              'access control', 'monitoring']
        keyword_counts = {kw: sum(df['mitigation'].str.contains(kw, case=False).fillna(False)) 
                         for kw in mitigation_keywords}
        
        axes[1, 1].bar(range(len(keyword_counts)), list(keyword_counts.values()), 
                      color='steelblue')
        axes[1, 1].set_xticks(range(len(keyword_counts)))
        axes[1, 1].set_xticklabels(list(keyword_counts.keys()), rotation=45, ha='right')
        axes[1, 1].set_ylabel('Frequency')
        axes[1, 1].set_title('Common Mitigation Strategies', fontsize=12, fontweight='bold')
        axes[1, 1].grid(True, alpha=0.3, axis='y')
        
        plt.tight_layout()
        plt.savefig('C:\\Users\\sudee\\OneDrive\\Desktop\\files\\retail_supply_chain_project\\retail_supply_chain\\screenshots\\mitigation_dashboard.png', dpi=300)
        print("✓ Mitigation dashboard saved")
    
    def generate_detailed_report(self, df):
        """Generate detailed security report"""
        report = {
            'analysis_date': datetime.now().isoformat(),
            'total_threats_identified': len(df),
            'critical_threats': len(df[df['severity'] == 'Critical']),
            'high_threats': len(df[df['severity'] == 'High']),
            'threats_by_category': df['threat_type'].value_counts().to_dict(),
            'endpoints_analyzed': len(df['endpoint'].unique()),
            'recommendations': [
                {
                    'priority': 'Critical',
                    'recommendation': 'Implement Multi-Factor Authentication (MFA)',
                    'rationale': 'Prevents account takeover and credential theft attacks',
                    'affected_endpoints': ['/api/users/authenticate']
                },
                {
                    'priority': 'High',
                    'recommendation': 'Deploy Web Application Firewall (WAF)',
                    'rationale': 'Protects against DDoS, injection attacks, and automated threats',
                    'affected_endpoints': 'All API endpoints'
                },
                {
                    'priority': 'High',
                    'recommendation': 'Implement Comprehensive Audit Logging',
                    'rationale': 'Enables incident detection, forensics, and compliance',
                    'affected_endpoints': 'All API endpoints'
                },
                {
                    'priority': 'Medium',
                    'recommendation': 'Establish API Rate Limiting and Throttling',
                    'rationale': 'Prevents resource exhaustion and abuse',
                    'affected_endpoints': ['/api/orders/create', '/api/analytics/reports']
                },
                {
                    'priority': 'Medium',
                    'recommendation': 'Conduct Regular Security Code Reviews',
                    'rationale': 'Identifies vulnerabilities before deployment',
                    'affected_endpoints': 'All new API endpoints'
                }
            ],
            'security_best_practices': [
                'Use HTTPS/TLS 1.3 for all API communication',
                'Implement OAuth 2.0 or OpenID Connect for authentication',
                'Apply principle of least privilege for all access control',
                'Encrypt sensitive data at rest and in transit',
                'Regular security testing (SAST, DAST, penetration testing)',
                'Maintain security patch management program',
                'Implement API gateway for centralized security controls',
                'Use request signing for critical operations',
                'Deploy intrusion detection/prevention systems (IDS/IPS)',
                'Establish incident response plan'
            ]
        }
        
        return report

def main():
    """Main execution"""
    print("=" * 70)
    print("STRIDE SECURITY THREAT ANALYSIS")
    print("Retail Supply Chain API Security Assessment")
    print("=" * 70)
    
    analyzer = STRIDEThreatAnalyzer()
    
    # Analyze threats
    print("\nAnalyzing security threats across API endpoints...")
    threats_df = analyzer.analyze_threats()
    
    print(f"\n✓ Identified {len(threats_df)} security threats across {len(analyzer.api_endpoints)} API endpoints")
    print(f"  - Critical: {len(threats_df[threats_df['severity'] == 'Critical'])}")
    print(f"  - High: {len(threats_df[threats_df['severity'] == 'High'])}")
    print(f"  - Medium: {len(threats_df[threats_df['severity'] == 'Medium'])}")
    
    # Create visualizations
    print("\nGenerating security visualizations...")
    analyzer.create_risk_matrix(threats_df)
    analyzer.create_mitigation_dashboard(threats_df)
    
    # Generate detailed report
    report = analyzer.generate_detailed_report(threats_df)
    
    # Save outputs
    threats_df.to_csv('C:\\Users\\sudee\\OneDrive\\Desktop\\files\\retail_supply_chain_project\\retail_supply_chain\\data_samples\\stride_threats.csv', index=False)
    
    with open('C:\\Users\\sudee\\OneDrive\\Desktop\\files\\retail_supply_chain_project\\retail_supply_chain\\data_samples\\security_report.json', 'w') as f:
        json.dump(report, f, indent=2)
    
    print("\n✓ Security analysis complete!")
    print("✓ Threat data saved to: data_samples/stride_threats.csv")
    print("✓ Detailed report saved to: data_samples/security_report.json")
    
    # Print summary
    print("\n" + "=" * 70)
    print("TOP SECURITY RECOMMENDATIONS")
    print("=" * 70)
    for rec in report['recommendations'][:3]:
        print(f"\n[{rec['priority']}] {rec['recommendation']}")
        print(f"  Rationale: {rec['rationale']}")
    
    print("\n" + "=" * 70)

if __name__ == '__main__':
    main()
