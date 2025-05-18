import { Injectable }         from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { Observable, firstValueFrom }         from 'rxjs';
import { ModelResponse, RawModelsResponse }      from './models.api';
import { environment } from 'src/environment/environment.prod';
import { OtherTag, PipelineTag, SortField, SortOrder } from 'src/app/models/tags';

export interface ModelFilters {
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
// TODO: uncomment when the backend is ready
  // searchByName(name: string, limit = 10, offset = 0): Observable<RawModelsResponse> {
  //   const params = new HttpParams()
  //     .set('q', name)
  //     .set('limit', limit.toString())
  //     .set('offset', offset.toString());

  //   return this.http.get<RawModelsResponse>('/models/search', { params });
  // }
}