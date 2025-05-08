import { Injectable }         from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { Observable, firstValueFrom }         from 'rxjs';
import { environment } from 'src/environment/environment.prod';
import { DatasetResponse } from './datasets.api';

export interface DatasetFilters {
  licences?:     string[];
  languages?:    string[];
  libraries?:    string[];
  tasks?:        string[];
  task_categories?:string[];
  other?:   string[];
  size_categories?: string[];
  modalities?: string[];
  tasks_ids?: string[];
  formats?: string[];
  datasets?:     string[];
  limit?:        number;
  offset?:       number;
}

@Injectable({ providedIn: 'root' })
export class DatasetsApiService {
  private readonly BASE = `${environment.apiUrl}/filter/datasets`;
  
  constructor(private http: HttpClient) {}

  async list(filters: DatasetFilters = {}): Promise<DatasetResponse[]> {
    let params = new HttpParams();
    Object.entries(filters).forEach(([key, value]) => {
      if (Array.isArray(value)) {
        value.forEach(v => (params = params.append(key, v)));
      } else if (value != null) {
        params = params.set(key, value.toString());
      }
    });
    const request$: Observable<DatasetResponse[]> =
      this.http.get<DatasetResponse[]>(this.BASE, { params });
    return await firstValueFrom(request$);
  }
}
