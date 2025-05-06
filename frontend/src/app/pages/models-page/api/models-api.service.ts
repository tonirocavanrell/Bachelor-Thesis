import { Injectable }         from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { Observable, firstValueFrom }         from 'rxjs';
import { ModelResponse }      from './models.api';
import { environment } from 'src/environment/environment.prod';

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
  private readonly BASE = `${environment.apiUrl}/filter/models`;
  
  constructor(private http: HttpClient) {}

  async list(filters: ModelFilters = {}): Promise<ModelResponse[]> {
    let params = new HttpParams();
    Object.entries(filters).forEach(([key, value]) => {
      if (Array.isArray(value)) {
        value.forEach(v => (params = params.append(key, v)));
      } else if (value != null) {
        params = params.set(key, value.toString());
      }
    });
    const request$: Observable<ModelResponse[]> =
      this.http.get<ModelResponse[]>(this.BASE, { params });
    return await firstValueFrom(request$);
  }
}
