// src/app/pages/models-page/models-api.service.ts
import { Injectable }         from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { Observable }         from 'rxjs';
import { ModelResponse }      from './models.api';

export interface ModelFilters {
  regions?:      string[];
  licences?:     string[];
  languages?:    string[];
  libraries?:    string[];
  tasks?:        string[];
  pipeline_tags?:string[];    // e.g. ['feature_extraction','text_classification']
  other_tags?:   string[];
  datasets?:     string[];
  limit?:        number;
  offset?:       number;
}

@Injectable({ providedIn: 'root' })
export class ModelsApiService {
  private readonly BASE = '/models';   // adjust if your API sits under /api/models

  constructor(private http: HttpClient) {}

  list(filters: ModelFilters = {}): Observable<ModelResponse[]> {
    let params = new HttpParams();

    // helper to append arrays
    const appendArray = (key: string, arr?: string[]) => {
      if (!arr?.length) return;
      arr.forEach(v => params = params.append(key, v));
    };

    appendArray('regions',      filters.regions);
    appendArray('licences',     filters.licences);
    appendArray('languages',    filters.languages);
    appendArray('libraries',    filters.libraries);
    appendArray('tasks',        filters.tasks);
    appendArray('pipeline_tags',filters.pipeline_tags);
    appendArray('other_tags',   filters.other_tags);
    appendArray('datasets',     filters.datasets);

    if (filters.limit  != null) params = params.set('limit',  filters.limit.toString());
    if (filters.offset != null) params = params.set('offset', filters.offset.toString());

    return this.http.get<ModelResponse[]>(this.BASE, { params });
  }
}
