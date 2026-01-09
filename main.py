"""
Main entry point for the Technosignature Detection Pipeline
"""

import os
import sys
import logging
import yaml
from pathlib import Path

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.data_acquisition.data_loader import DataLoader
from src.preprocessing.preprocessor import LightCurvePreprocessor
from src.feature_engineering.feature_extractor import FeatureExtractor
from src.anomaly_detection.detector import AnomalyDetector
from src.visualization.plotter import LightCurvePlotter
from src.evaluation.evaluator import ModelEvaluator


def load_config(config_path='config/config.yaml'):
    """Load configuration file"""
    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)
    return config


def setup_logging(config):
    """Setup logging configuration"""
    log_dir = Path('logs')
    log_dir.mkdir(exist_ok=True)
    
    logging.basicConfig(
        level=getattr(logging, config['logging']['level']),
        format=config['logging']['format'],
        handlers=[
            logging.FileHandler(config['logging']['file']),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger(__name__)


def create_directories(config):
    """Create necessary directories"""
    directories = [
        config['data']['raw_data_path'],
        config['data']['processed_data_path'],
        config['data']['sample_data_path'],
        config['output']['results_path'],
        config['output']['models_path'],
        config['output']['plots_path'],
        config['output']['reports_path'],
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)


def main():
    """Main pipeline execution"""
    
    # Load configuration
    print("=" * 70)
    print("TECHNOSIGNATURE DETECTION PIPELINE")
    print("=" * 70)
    
    config = load_config()
    logger = setup_logging(config)
    create_directories(config)
    
    logger.info("Starting Technosignature Detection Pipeline")
    
    # Step 1: Data Acquisition
    logger.info("Step 1: Loading data...")
    data_loader = DataLoader(config)
    light_curves = data_loader.load_sample_data()
    logger.info(f"Loaded {len(light_curves)} light curves")
    
    # Step 2: Preprocessing
    logger.info("Step 2: Preprocessing light curves...")
    preprocessor = LightCurvePreprocessor(config)
    processed_curves = []
    for lc in light_curves:
        processed_lc = preprocessor.preprocess(lc)
        processed_curves.append(processed_lc)
    logger.info(f"Preprocessed {len(processed_curves)} light curves")
    
    # Step 3: Feature Engineering
    logger.info("Step 3: Extracting features...")
    feature_extractor = FeatureExtractor(config)
    features_list = []
    for lc in processed_curves:
        features = feature_extractor.extract_all_features(lc)
        features_list.append(features)
    logger.info(f"Extracted features from {len(features_list)} light curves")
    
    # Step 4: Anomaly Detection
    logger.info("Step 4: Detecting anomalies...")
    detector = AnomalyDetector(config)
    results = detector.detect_anomalies(processed_curves, features_list)
    
    n_anomalies = sum([1 for r in results if r['is_anomaly']])
    logger.info(f"Detected {n_anomalies} potential anomalies")
    
    # Step 5: Visualization
    logger.info("Step 5: Generating visualizations...")
    plotter = LightCurvePlotter(config)
    
    for idx, (lc, result) in enumerate(zip(processed_curves, results)):
        if result['is_anomaly']:
            plotter.plot_light_curve_with_anomalies(
                lc, 
                result['anomaly_scores'],
                filename=f"anomaly_{idx}.png"
            )
    
    # Generate summary plots
    plotter.plot_anomaly_summary(results, filename="anomaly_summary.png")
    logger.info("Visualizations saved to results/plots/")
    
    # Step 6: Evaluation and Reporting
    logger.info("Step 6: Generating evaluation report...")
    evaluator = ModelEvaluator(config)
    report = evaluator.generate_report(results, features_list)
    evaluator.save_report(report, "detection_report.txt")
    
    logger.info("Pipeline completed successfully!")
    print("\n" + "=" * 70)
    print("PIPELINE COMPLETED")
    print(f"Results saved to: {config['output']['results_path']}")
    print(f"Plots saved to: {config['output']['plots_path']}")
    print(f"Reports saved to: {config['output']['reports_path']}")
    print("=" * 70)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        logging.error(f"Pipeline failed with error: {str(e)}", exc_info=True)
        sys.exit(1)
