import { Injectable }         from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { Observable, firstValueFrom }         from 'rxjs';
import { ModelResponse, RawModelsResponse }      from './models.api';
import { environment } from 'src/environment/environment.prod';
import { OtherTag, PipelineTag, SortField, SortOrder } from 'src/app/models/tags';

export interface ModelFilters {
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

@Injectable({ providedIn: 'root' })
export class ModelsApiService {
  private readonly BASE = `${environment.apiUrl}/filter/models`;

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
    return this.http.get<RawModelsResponse>(this.BASE, { params });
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
    return this.http.get(`${this.BASE}/export_csv`, {
      params,
      responseType: 'blob'
    });
  }
}