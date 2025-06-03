import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from 'src/environment/environment.prod';

interface TaskGroup {
  name: string;
  chips: string[];
}

@Injectable({ providedIn: 'root' })
export class TasksApiService {
  private readonly BASE = `${environment.apiUrl}/filter`;

  constructor(private http: HttpClient) {}

  /** GET /filter/task-filterable → Lista de nombres de tareas */
  getTaskFilters(): Observable<TaskGroup[]> {
    return this.http.get<TaskGroup[]>(`${this.BASE}/task-filterable`);
  }
}
