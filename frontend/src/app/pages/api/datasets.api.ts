export interface RawDatasetResponse {
  total_count: number;
  list_datasets: DatasetResponse[];
}

export interface DatasetResponse {
  dataset_id:     string;
  author:         string;
  repository_id:  number;
  downloads:      number;
  likes:          number;
  created_at:     string;
}