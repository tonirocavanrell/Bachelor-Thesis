export interface ModelResponse {
    model_id:      string;
    size:          number;
    repository_id: number;
    downloads:     number;
    likes:         number;
    created_at:    string;
  }

export interface RawModelsResponse {
  total_count: number;
  list_models: ModelResponse[];
}
