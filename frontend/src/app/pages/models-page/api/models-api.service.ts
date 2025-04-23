import { Injectable }         from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { Observable, firstValueFrom }         from 'rxjs';
import { ModelResponse, RawModelsResponse }      from './models.api';
import { environment } from 'src/environment/environment.prod';
import { OtherTag, PipelineTag, SortField, SortOrder } from '../../../models/tags';

export interface ModelFilters {
  regions?:       string[];
  licences?:      string[];
  languages?:     string[];
  libraries?:     string[];
  tasks?:         string[];
  other_tags?:    OtherTag[];
  pipeline_tags?: PipelineTag[];
  sortField?:     SortField;
  sortOrder?:     SortOrder;
  datasets?:      string[];
  limit?:         number;
  offset?:        number;
}

@Injectable({ providedIn: 'root' })
export class ModelsApiService {
  private readonly BASE = `${environment.apiUrl}/filter/models`;
  
  constructor(private http: HttpClient) {}

  // async list(filters: ModelFilters = {}): Promise<ModelResponse[]> {
  //   let params = new HttpParams();
  //   Object.entries(filters).forEach(([key, value]) => {
  //     if (Array.isArray(value)) {
  //       value.forEach(v => (params = params.append(key, v)));
  //     } else if (value != null) {
  //       params = params.set(key, value.toString());
  //     }
  //   });
  //   const request$: Observable<ModelResponse[]> =
  //     this.http.get<ModelResponse[]>(this.BASE, { params });
  //   return await firstValueFrom(request$);
  // }
  list(filters: ModelFilters = {}): Observable<RawModelsResponse> {
    let params = new HttpParams();
    Object.entries(filters).forEach(([key, value]) => {
      if (Array.isArray(value)) {
        value.forEach(v => (params = params.append(key, v)));
      } else if (value != null) {
        params = params.set(key, value.toString());
      }
    });
  
    return this.http.get<RawModelsResponse>(this.BASE, { params });
  }
}
