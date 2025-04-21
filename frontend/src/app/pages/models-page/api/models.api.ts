export interface ModelResponse {
    repository_id: number;
    full_name:     string;
    category:      string;
    last_update:   string;   // ISO date string
    downloads:     number;
    likes:         number;
    score:         number;
    // …add any other fields your API returns…
  }