#!/usr/bin/env bash
set -euo pipefail
mysql -h"127.0.0.1" -P"3306" -u"kms" -p"123456" <<'SQL'
CREATE DATABASE IF NOT EXISTS kms CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE kms;
CREATE TABLE IF NOT EXISTS metadata (
  id INT PRIMARY KEY AUTO_INCREMENT,
  config_key VARCHAR(100) UNIQUE NOT NULL,
  config_value VARCHAR(255) NOT NULL
);
CREATE TABLE IF NOT EXISTS metrics (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  host_id VARCHAR(64) NOT NULL,
  timestamp DATETIME NOT NULL,
  cpu_usage FLOAT NOT NULL,
  memory_usage FLOAT NOT NULL,
  disk_usage FLOAT NOT NULL,
  net_bandwidth BIGINT NOT NULL,
  disk_io BIGINT NOT NULL,
  KEY idx_host_time (host_id, timestamp)
);
CREATE TABLE IF NOT EXISTS alerts (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  metric_type VARCHAR(32) NOT NULL,
  value DOUBLE NOT NULL,
  threshold DOUBLE NOT NULL,
  alert_level VARCHAR(16) NOT NULL,
  timestamp DATETIME NOT NULL,
  description VARCHAR(255)
);
INSERT IGNORE INTO metadata (config_key, config_value) VALUES
 ('collect_interval_sec','60'),
 ('threshold_cpu','80'),
 ('threshold_memory','80'),
 ('threshold_bandwidth','70'),
 ('threshold_disk_io','70');
SQL
