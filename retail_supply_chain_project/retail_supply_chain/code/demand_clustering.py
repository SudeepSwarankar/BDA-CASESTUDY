#!/usr/bin/env python3
"""
Clustering Analysis for Demand Grouping
Uses K-means clustering to identify customer demand patterns
"""
import numpy as np
import json
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score, davies_bouldin_score
import matplotlib.pyplot as plt
import seaborn as sns

class DemandClusteringAnalysis:
    """Perform clustering analysis on retail demand data"""
    
    def __init__(self, n_clusters=4):
        self.n_clusters = n_clusters
        self.scaler = StandardScaler()
        self.kmeans = None
        
    def prepare_features(self, data):
        """
        Prepare feature matrix from MapReduce output
        
        Features:
        - Average quantity per transaction
        - Total quantity sold
        - Stock turnover ratio
        - Transaction frequency
        - Geographic diversity
        """
        features = []
        keys = []
        
        for record in data:
            avg_quantity = record['average_quantity']
            total_quantity = record['total_quantity']
            avg_stock = record['average_stock']
            transaction_count = record['transaction_count']
            unique_locations = record['unique_locations']
            
            # Compute derived metrics
            turnover_ratio = total_quantity / avg_stock if avg_stock > 0 else 0
            
            feature_vector = [
                avg_quantity,
                total_quantity,
                turnover_ratio,
                transaction_count,
                unique_locations
            ]
            
            features.append(feature_vector)
            keys.append(record['key'])
        
        return np.array(features), keys
    
    def find_optimal_clusters(self, features, max_clusters=10):
        """Use elbow method and silhouette score to find optimal clusters"""
        inertias = []
        silhouette_scores = []
        
        for k in range(2, max_clusters + 1):
            kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
            labels = kmeans.fit_predict(features)
            
            inertias.append(kmeans.inertia_)
            silhouette_scores.append(silhouette_score(features, labels))
        
        # Plot elbow curve
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
        
        ax1.plot(range(2, max_clusters + 1), inertias, 'bo-')
        ax1.set_xlabel('Number of Clusters')
        ax1.set_ylabel('Inertia')
        ax1.set_title('Elbow Method')
        ax1.grid(True)
        
        ax2.plot(range(2, max_clusters + 1), silhouette_scores, 'ro-')
        ax2.set_xlabel('Number of Clusters')
        ax2.set_ylabel('Silhouette Score')
        ax2.set_title('Silhouette Analysis')
        ax2.grid(True)
        
        plt.tight_layout()
        plt.savefig('C:\\Users\\sudee\\OneDrive\\Desktop\\files\\retail_supply_chain_project\\retail_supply_chain\\screenshots\\cluster_optimization.png', dpi=300)
        print("Cluster optimization plot saved")
        
        return silhouette_scores
    
    def fit_and_analyze(self, features, keys):
        """Fit K-means model and analyze clusters"""
        # Standardize features
        features_scaled = self.scaler.fit_transform(features)
        
        # Fit K-means
        self.kmeans = KMeans(n_clusters=self.n_clusters, random_state=42, n_init=10)
        labels = self.kmeans.fit_predict(features_scaled)
        
        # Calculate cluster metrics
        silhouette = silhouette_score(features_scaled, labels)
        davies_bouldin = davies_bouldin_score(features_scaled, labels)
        
        print(f"\nClustering Performance Metrics:")
        print(f"Silhouette Score: {silhouette:.3f}")
        print(f"Davies-Bouldin Index: {davies_bouldin:.3f}")
        
        # Analyze clusters
        self.analyze_cluster_characteristics(features, labels, keys)
        
        return labels
    
    def analyze_cluster_characteristics(self, features, labels, keys):
        """Analyze and visualize cluster characteristics"""
        feature_names = ['Avg Quantity', 'Total Quantity', 'Turnover Ratio', 
                        'Transactions', 'Locations']
        
        # Create cluster profiles
        cluster_profiles = {}
        for i in range(self.n_clusters):
            cluster_mask = labels == i
            cluster_features = features[cluster_mask]
            
            profile = {
                'size': np.sum(cluster_mask),
                'mean_features': np.mean(cluster_features, axis=0),
                'std_features': np.std(cluster_features, axis=0)
            }
            cluster_profiles[i] = profile
            
            print(f"\n--- Cluster {i} Profile ---")
            print(f"Size: {profile['size']} products")
            for j, fname in enumerate(feature_names):
                print(f"{fname}: {profile['mean_features'][j]:.2f} (±{profile['std_features'][j]:.2f})")
        
        # Visualize cluster profiles
        self.visualize_clusters(cluster_profiles, feature_names)
        
        return cluster_profiles
    
    def visualize_clusters(self, cluster_profiles, feature_names):
        """Create visualization of cluster characteristics"""
        fig, axes = plt.subplots(2, 3, figsize=(15, 10))
        axes = axes.flatten()
        
        colors = sns.color_palette("husl", self.n_clusters)
        
        for i, fname in enumerate(feature_names):
            ax = axes[i]
            means = [cluster_profiles[c]['mean_features'][i] for c in range(self.n_clusters)]
            stds = [cluster_profiles[c]['std_features'][i] for c in range(self.n_clusters)]
            
            x_pos = np.arange(self.n_clusters)
            ax.bar(x_pos, means, yerr=stds, color=colors, alpha=0.7, capsize=5)
            ax.set_xlabel('Cluster')
            ax.set_ylabel(fname)
            ax.set_title(f'{fname} by Cluster')
            ax.set_xticks(x_pos)
            ax.grid(True, alpha=0.3)
        
        # Cluster sizes
        ax = axes[-1]
        sizes = [cluster_profiles[c]['size'] for c in range(self.n_clusters)]
        ax.pie(sizes, labels=[f'Cluster {i}' for i in range(self.n_clusters)], 
               autopct='%1.1f%%', colors=colors)
        ax.set_title('Cluster Size Distribution')
        
        plt.tight_layout()
        plt.savefig('C:\\Users\\sudee\\OneDrive\\Desktop\\files\\retail_supply_chain_project\\retail_supply_chain\\screenshots\\cluster_profiles.png', dpi=300)
        print("\nCluster profiles visualization saved")

def main():
    """Main execution function"""
    # Simulate loading MapReduce output
    print("Loading MapReduce output for clustering analysis...")
    
    # Sample data (in practice, load from Hadoop output)
    sample_data = [
        {'key': 'P001|NYC', 'average_quantity': 45.2, 'total_quantity': 2260, 
         'average_stock': 150, 'transaction_count': 50, 'unique_locations': 3},
        {'key': 'P002|LA', 'average_quantity': 12.5, 'total_quantity': 625, 
         'average_stock': 80, 'transaction_count': 50, 'unique_locations': 2},
        {'key': 'P003|CHI', 'average_quantity': 89.3, 'total_quantity': 4465, 
         'average_stock': 200, 'transaction_count': 50, 'unique_locations': 5},
        {'key': 'P004|HOU', 'average_quantity': 5.8, 'total_quantity': 290, 
         'average_stock': 40, 'transaction_count': 50, 'unique_locations': 1},
        {'key': 'P005|PHX', 'average_quantity': 67.4, 'total_quantity': 3370, 
         'average_stock': 180, 'transaction_count': 50, 'unique_locations': 4},
        {'key': 'P006|SF', 'average_quantity': 23.8, 'total_quantity': 1190, 
         'average_stock': 95, 'transaction_count': 50, 'unique_locations': 3},
        {'key': 'P007|SEA', 'average_quantity': 98.2, 'total_quantity': 4910, 
         'average_stock': 250, 'transaction_count': 50, 'unique_locations': 6},
        {'key': 'P008|MIA', 'average_quantity': 8.3, 'total_quantity': 415, 
         'average_stock': 50, 'transaction_count': 50, 'unique_locations': 2},
        {'key': 'P009|BOS', 'average_quantity': 54.6, 'total_quantity': 2730, 
         'average_stock': 165, 'transaction_count': 50, 'unique_locations': 4},
        {'key': 'P010|DEN', 'average_quantity': 31.7, 'total_quantity': 1585, 
         'average_stock': 110, 'transaction_count': 50, 'unique_locations': 3},
    ]
    
    # Initialize clustering
    analyzer = DemandClusteringAnalysis(n_clusters=4)
    
    # Prepare features
    features, keys = analyzer.prepare_features(sample_data)
    
    # Find optimal clusters
    analyzer.find_optimal_clusters(features, max_clusters=8)
    
    # Fit and analyze
    labels = analyzer.fit_and_analyze(features, keys)
    
    # Save cluster assignments
    results = []
    for i, key in enumerate(keys):
        results.append({
            'key': key,
            'cluster': int(labels[i]),
            'demand_pattern': f"Pattern_{labels[i]}"
        })
    
    with open('C:\\Users\\sudee\\OneDrive\\Desktop\\files\\retail_supply_chain_project\\retail_supply_chain\\data_samples\\cluster_results.json', 'w') as f:
        json.dump(results, f, indent=2)
    
    print("\n✓ Clustering analysis complete!")
    print("✓ Results saved to data_samples/cluster_results.json")

if __name__ == '__main__':
    main()
