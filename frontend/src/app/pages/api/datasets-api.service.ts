import { Injectable }         from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { Observable }         from 'rxjs';
import { environment } from 'environment/environment.prod';
import { SortField, SortOrder } from 'app/models/tags';
import { RawDatasetResponse } from './datasets.api';

export interface DatasetFilters {
  search_text?: string;
  licences?:      string[];
  languages?:     string[];
  libraries?:     string[];
  size_categories?: string[];
  modalities?: string[];
  tasks_ids?: string[];
  formats?: string[];
  task_categories?: string[];
  disciplines?: string[];
  date_min?:        string | null;
  date_max?:        string | null;
  downloads_min?: number,
  downloads_max?: number,
  likes_min?:     number,
  likes_max?:     number,
  sort_field?:     SortField;
  sort_order?:     SortOrder;
  limit?:         number;
  offset?:        number;
}

export interface CategoryFilter {
  category: string;
  options: { [value: string]: string };
}

@Injectable({ providedIn: 'root' })
export class DatasetsApiService {
  private readonly BASE = `${environment.apiUrl}/filter`;
  
  constructor(private http: HttpClient) {}

  list(filters: DatasetFilters = {
    limit:       10,
    offset:      0
  }): Observable<RawDatasetResponse> {
    let params = new HttpParams();
    Object.entries(filters).forEach(([key, value]) => {
      if (Array.isArray(value)) {
        value.forEach(v => (params = params.append(key, v)));
      } else if (value != null) {
        params = params.set(key, value.toString());
      }
    });
  
    return this.http.get<RawDatasetResponse>(`${this.BASE}/datasets`, { params });
  }

  /** GET /filter/tag-filters */
    getTagFilters(): Observable<CategoryFilter[]> {
      return this.http.get<CategoryFilter[]>(`${this.BASE}/tag-filters?type=dataset`);
    }
}
