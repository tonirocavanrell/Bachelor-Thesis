import { Injectable }         from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { Observable }         from 'rxjs';
import { RawModelsResponse }      from './models.api';
import { environment } from 'environment/environment.prod';
import { OtherTag, PipelineTag, SortField, SortOrder } from 'app/models/tags';

export interface ModelFilters {
  search_text?:   string[];
  tasks?:         string[];
  regions?:       string[];
  licences?:      string[];
  languages?:     string[];
  libraries?:     string[];
  other_tags?:    OtherTag[];
  pipeline_tags?: PipelineTag[];
  date_min?:   string;
  date_max?:   string;
  downloads_min?: number,
  downloads_max?: number,
  likes_min?:     number,
  likes_max?:     number,
  sort_field?:     SortField;
  sort_order?:     SortOrder;
  datasets?:      string[];
  limit?:         number;
  offset?:        number;
}

export interface CategoryFilter {
  category: string;
  options: { [value: string]: string };
}

@Injectable({ providedIn: 'root' })
export class ModelsApiService {
  private readonly BASE = `${environment.apiUrl}/filter`;

  constructor(private http: HttpClient) {}

  /** GET /filter/models?… */
  list(filters: ModelFilters = {}): Observable<RawModelsResponse> {
    let params = new HttpParams();
    Object.entries(filters).forEach(([key, value]) => {
      if (Array.isArray(value)) {
        value.forEach(v => {
          let toAppend = v;
          if (key === 'pipeline_tags') {
            toAppend = (v as string)
              .split(' ')
              .map((w: string) => w.charAt(0).toUpperCase() + w.slice(1).toLowerCase())
              .join(' ');
          }
          params = params.append(key, toAppend);
        });
      } else if (value != null) {
        params = params.set(key, value.toString());
      }
    });
    return this.http.get<RawModelsResponse>(`${this.BASE}/models`, { params });
  }

  /** GET /filter/models/export_csv?…  returns a Blob (CSV) */
  exportCsv(filters: ModelFilters = {}): Observable<Blob> {
    let params = new HttpParams();
    Object.entries(filters).forEach(([key, value]) => {
      if (Array.isArray(value)) {
        value.forEach(v => {
          let toAppend = v;
          if (key === 'pipeline_tags') {
            toAppend = (v as string)
              .split(' ')
              .map((w: string) => w.charAt(0).toUpperCase() + w.slice(1).toLowerCase())
              .join(' ');
          }
          params = params.append(key, toAppend);
        });
      } else if (value != null) {
        params = params.set(key, value.toString());
      }
    });
    return this.http.get(`${this.BASE}/models/export_csv`, {
      params,
      responseType: 'blob'
    });
  }


  /** GET /filter/tag-filters */
  getTagFilters(): Observable<CategoryFilter[]> {
    return this.http.get<CategoryFilter[]>(`${this.BASE}/tag-filters?type=model`);
  }
}