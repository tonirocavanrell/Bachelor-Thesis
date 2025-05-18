import { Injectable }         from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { Observable, firstValueFrom }         from 'rxjs';
import { environment } from 'src/environment/environment.prod';
import { OtherTag, PipelineTag, SortField, SortOrder } from 'src/app/models/tags';
import { RawDatasetResponse } from './datasets.api';

export interface DatasetFilters {
  licences?:      string[];
  languages?:     string[];
  libraries?:     string[];
  size_categories?: string[];
  modalities?: string[];
  tasks_ids?: string[];
  formats?: string[];
  task_categories?: string[];
  disciplines?: string[];
  tasks?:         string[];
  date_min?:   string;
  date_max?:   string;
  downloads_min?: number,
  downloads_max?: number,
  likes_min?:     number,
  likes_max?:     number,
  sortField?:     SortField;
  sortOrder?:     SortOrder;
  limit?:         number;
  offset?:        number;
}

@Injectable({ providedIn: 'root' })
export class DatasetsApiService {
  private readonly BASE = `${environment.apiUrl}/filter/datasets`;
  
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
  
    return this.http.get<RawDatasetResponse>(this.BASE, { params });
  }
}
