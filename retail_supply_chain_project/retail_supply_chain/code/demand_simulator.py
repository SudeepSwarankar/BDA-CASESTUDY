#!/usr/bin/env python3
"""
Demand Scenario Simulator
Uses statistical models and scenario generation to predict supply chain demand
Simulates GPT-like text generation for demand patterns
"""
import numpy as np
import pandas as pd
import json
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
import seaborn as sns

class DemandScenarioSimulator:
    """
    Simulates various demand scenarios for retail supply chain
    Uses probabilistic models and pattern recognition
    """
    
    def __init__(self, seed=42):
        np.random.seed(seed)
        self.scenarios = {}
        
    def generate_baseline_demand(self, product_id, days=90):
        """Generate baseline demand pattern with seasonality"""
        dates = pd.date_range(start=datetime.now(), periods=days, freq='D')
        
        # Base demand with trend
        base = 100 + np.arange(days) * 0.5
        
        # Weekly seasonality (higher on weekends)
        weekly_pattern = 20 * np.sin(2 * np.pi * np.arange(days) / 7)
        
        # Monthly seasonality
        monthly_pattern = 30 * np.sin(2 * np.pi * np.arange(days) / 30)
        
        # Random noise
        noise = np.random.normal(0, 10, days)
        
        demand = base + weekly_pattern + monthly_pattern + noise
        demand = np.maximum(demand, 10)  # Minimum demand of 10
        
        return pd.DataFrame({
            'date': dates,
            'product_id': product_id,
            'baseline_demand': demand.astype(int)
        })
    
    def simulate_scenario(self, scenario_type, baseline_df):
        """
        Simulate different demand scenarios
        
        Scenarios:
        - normal: Standard demand pattern
        - peak_season: Holiday/promotional period
        - supply_disruption: Sudden demand spike due to competitor shortage
        - economic_downturn: Reduced demand
        - viral_trend: Social media driven demand surge
        """
        df = baseline_df.copy()
        
        if scenario_type == 'normal':
            df['demand'] = df['baseline_demand']
            df['scenario'] = 'Normal Operations'
            
        elif scenario_type == 'peak_season':
            # Gradual increase leading to peak, then gradual decrease
            days = len(df)
            peak_mult = 1 + 0.8 * np.exp(-((np.arange(days) - days/2)**2) / (days/4)**2)
            df['demand'] = (df['baseline_demand'] * peak_mult).astype(int)
            df['scenario'] = 'Peak Season (Holiday)'
            
        elif scenario_type == 'supply_disruption':
            # Sudden spike due to competitor stock-out
            days = len(df)
            spike_start = days // 3
            spike_duration = 14
            df['demand'] = df['baseline_demand'].copy()
            spike_mask = (np.arange(days) >= spike_start) & (np.arange(days) < spike_start + spike_duration)
            df.loc[spike_mask, 'demand'] = (df.loc[spike_mask, 'baseline_demand'] * 2.5).astype(int)
            df['scenario'] = 'Supply Disruption Impact'
            
        elif scenario_type == 'economic_downturn':
            # Gradual decrease in demand
            days = len(df)
            decline_factor = np.linspace(1.0, 0.6, days)
            df['demand'] = (df['baseline_demand'] * decline_factor).astype(int)
            df['scenario'] = 'Economic Downturn'
            
        elif scenario_type == 'viral_trend':
            # Sudden surge followed by decline
            days = len(df)
            viral_start = days // 4
            viral_curve = np.zeros(days)
            for i in range(days):
                if i < viral_start:
                    viral_curve[i] = 1.0
                else:
                    days_since_viral = i - viral_start
                    viral_curve[i] = 1.0 + 3.0 * np.exp(-days_since_viral / 10)
            df['demand'] = (df['baseline_demand'] * viral_curve).astype(int)
            df['scenario'] = 'Viral Social Media Trend'
            
        elif scenario_type == 'weather_impact':
            # Random weather-related demand spikes
            days = len(df)
            weather_events = np.random.poisson(0.1, days)
            weather_mult = 1 + weather_events * 0.5
            df['demand'] = (df['baseline_demand'] * weather_mult).astype(int)
            df['scenario'] = 'Weather-Related Demand'
        
        # Add confidence intervals
        df['lower_bound'] = (df['demand'] * 0.85).astype(int)
        df['upper_bound'] = (df['demand'] * 1.15).astype(int)
        
        return df
    
    def generate_multiple_scenarios(self, product_id='P001', days=90):
        """Generate all scenario types for comparison"""
        baseline = self.generate_baseline_demand(product_id, days)
        
        scenarios = ['normal', 'peak_season', 'supply_disruption', 
                    'economic_downturn', 'viral_trend', 'weather_impact']
        
        results = {}
        for scenario_type in scenarios:
            results[scenario_type] = self.simulate_scenario(scenario_type, baseline)
        
        self.scenarios = results
        return results
    
    def simulate_text_based_demand_prompt(self, scenario_description):
        """
        Simulate GPT-style demand prediction from text description
        This mimics how GPT would interpret demand scenarios
        """
        # Parse scenario description for keywords
        scenario_lower = scenario_description.lower()
        
        # Keyword-based scenario detection (simulating GPT understanding)
        if any(word in scenario_lower for word in ['holiday', 'christmas', 'peak', 'promotion']):
            return self.scenarios.get('peak_season')
        elif any(word in scenario_lower for word in ['disruption', 'shortage', 'competitor']):
            return self.scenarios.get('supply_disruption')
        elif any(word in scenario_lower for word in ['recession', 'downturn', 'crisis']):
            return self.scenarios.get('economic_downturn')
        elif any(word in scenario_lower for word in ['viral', 'trending', 'social media']):
            return self.scenarios.get('viral_trend')
        elif any(word in scenario_lower for word in ['weather', 'storm', 'natural']):
            return self.scenarios.get('weather_impact')
        else:
            return self.scenarios.get('normal')
    
    def visualize_scenarios(self):
        """Create comprehensive visualization of all scenarios"""
        fig, axes = plt.subplots(3, 2, figsize=(16, 12))
        axes = axes.flatten()
        
        colors = sns.color_palette("husl", 6)
        
        for idx, (scenario_name, df) in enumerate(self.scenarios.items()):
            ax = axes[idx]
            
            # Plot demand with confidence interval
            ax.plot(df['date'], df['demand'], color=colors[idx], linewidth=2, label='Demand')
            ax.fill_between(df['date'], df['lower_bound'], df['upper_bound'], 
                           color=colors[idx], alpha=0.2, label='Confidence Interval')
            
            # Plot baseline for reference
            ax.plot(df['date'], df['baseline_demand'], '--', color='gray', 
                   linewidth=1, alpha=0.6, label='Baseline')
            
            ax.set_title(df['scenario'].iloc[0], fontsize=12, fontweight='bold')
            ax.set_xlabel('Date')
            ax.set_ylabel('Demand Units')
            ax.legend(loc='upper left', fontsize=8)
            ax.grid(True, alpha=0.3)
            
            # Rotate x-axis labels
            plt.setp(ax.xaxis.get_majorticklabels(), rotation=45, ha='right')
        
        plt.tight_layout()
        plt.savefig('C:\\Users\\sudee\\OneDrive\\Desktop\\files\\retail_supply_chain_project\\retail_supply_chain\\screenshots\\demand_scenarios.png', dpi=300)
        print("✓ Demand scenarios visualization saved")
    
    def generate_summary_statistics(self):
        """Generate summary statistics for all scenarios"""
        summary = []
        
        for scenario_name, df in self.scenarios.items():
            stats = {
                'scenario': df['scenario'].iloc[0],
                'avg_demand': df['demand'].mean(),
                'peak_demand': df['demand'].max(),
                'min_demand': df['demand'].min(),
                'total_demand': df['demand'].sum(),
                'volatility': df['demand'].std(),
                'cv': (df['demand'].std() / df['demand'].mean()) * 100  # Coefficient of variation
            }
            summary.append(stats)
        
        summary_df = pd.DataFrame(summary)
        
        # Create summary visualization
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))
        
        # Average demand
        axes[0, 0].barh(summary_df['scenario'], summary_df['avg_demand'], color='steelblue')
        axes[0, 0].set_xlabel('Average Demand')
        axes[0, 0].set_title('Average Demand by Scenario')
        
        # Peak demand
        axes[0, 1].barh(summary_df['scenario'], summary_df['peak_demand'], color='coral')
        axes[0, 1].set_xlabel('Peak Demand')
        axes[0, 1].set_title('Peak Demand by Scenario')
        
        # Volatility
        axes[1, 0].barh(summary_df['scenario'], summary_df['volatility'], color='mediumseagreen')
        axes[1, 0].set_xlabel('Volatility (Std Dev)')
        axes[1, 0].set_title('Demand Volatility by Scenario')
        
        # Total demand
        axes[1, 1].barh(summary_df['scenario'], summary_df['total_demand'], color='mediumpurple')
        axes[1, 1].set_xlabel('Total Demand (90 days)')
        axes[1, 1].set_title('Total Demand by Scenario')
        
        plt.tight_layout()
        plt.savefig('C:\\Users\\sudee\\OneDrive\\Desktop\\files\\retail_supply_chain_project\\retail_supply_chain\\screenshots\\scenario_statistics.png', dpi=300)
        print("✓ Scenario statistics visualization saved")
        
        return summary_df

def main():
    """Main execution function"""
    print("=" * 60)
    print("DEMAND SCENARIO SIMULATION")
    print("=" * 60)
    
    simulator = DemandScenarioSimulator()
    
    # Generate all scenarios
    print("\nGenerating demand scenarios for Product P001...")
    scenarios = simulator.generate_multiple_scenarios(product_id='P001', days=90)
    
    # Visualize scenarios
    print("\nCreating visualizations...")
    simulator.visualize_scenarios()
    
    # Generate summary statistics
    print("\nCalculating summary statistics...")
    summary_df = simulator.generate_summary_statistics()
    
    print("\n" + "=" * 60)
    print("SCENARIO SUMMARY STATISTICS")
    print("=" * 60)
    print(summary_df.to_string(index=False))
    
    # Save detailed results
    for scenario_name, df in scenarios.items():
        output_path = f'C:\\Users\\sudee\\OneDrive\\Desktop\\files\\retail_supply_chain_project\\retail_supply_chain\\data_samples\\scenario_{scenario_name}.csv'
        df.to_csv(output_path, index=False)
    
    print(f"\n✓ Scenario data saved to data_samples/")
    
    # Test GPT-style prompt interpretation
    print("\n" + "=" * 60)
    print("GPT-STYLE DEMAND PREDICTION TEST")
    print("=" * 60)
    
    test_prompts = [
        "What happens to demand during Christmas holiday season?",
        "How does demand change when a competitor runs out of stock?",
        "Predict demand during an economic recession",
        "What if our product goes viral on TikTok?",
    ]
    
    for prompt in test_prompts:
        print(f"\nPrompt: {prompt}")
        result = simulator.simulate_text_based_demand_prompt(prompt)
        if result is not None:
            avg_demand = result['demand'].mean()
            peak_demand = result['demand'].max()
            print(f"  → Predicted Scenario: {result['scenario'].iloc[0]}")
            print(f"  → Avg Demand: {avg_demand:.0f} units")
            print(f"  → Peak Demand: {peak_demand:.0f} units")
    
    print("\n" + "=" * 60)
    print("✓ Demand simulation complete!")
    print("=" * 60)

if __name__ == '__main__':
    main()
