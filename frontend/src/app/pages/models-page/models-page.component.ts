import { Component, effect, signal, computed } from '@angular/core';
import { NgFor, CommonModule } from '@angular/common';
import { MatPaginatorModule, PageEvent } from '@angular/material/paginator';

import { TaskFilterComponent }  from '../../components/task-filter/task-filter.component';
import { FilterBarComponent }   from '../../components/filter-bar/filter-bar.component';
import { ModelCardComponent, ModelSummary } from '../../components/model-card/model-card.component';
import { ModelsApiService, ModelFilters } from './api/models-api.service';
import { ModelResponse } from './api/models.api';
import { MatProgressBarModule }            from '@angular/material/progress-bar';


@Component({
  selector: 'app-models-page',
  standalone: true,
  imports: [
    TaskFilterComponent, FilterBarComponent, ModelCardComponent,
    CommonModule, NgFor, MatPaginatorModule, MatProgressBarModule
  ],
  templateUrl: './models-page.component.html',
  styleUrls:  ['./models-page.component.scss']
})
export class ModelsPageComponent {
  public filters = signal<ModelFilters>({ limit:10, offset:0 });
  readonly viewModels = signal<ModelSummary[]>([]);
  readonly loading = signal(false);

  readonly totalCount = signal(0);

  constructor(private api: ModelsApiService) {
    effect(() => {
      const f = this.filters();
      this.loading.set(true);
      (async () => {
        try {
          const data = await this.api.list(f);
          this.processData(data);
        } catch (e) {
          console.error(e);
        } finally {
          this.loading.set(false);
        }
      })();
    });
  }

  private processData(data: any[]) {
    const summaries: ModelSummary[] = data
      .map(m => ({
        fullName:   m.model_id,
        category:   m.category,
        // SI last_update NO es un ISO válido, ponemos un fallback:
        lastUpdate: m.last_update && !isNaN(Date.parse(m.last_update))
          ? new Date(m.last_update)
          : null,
        downloads:  m.downloads,
        likes:      m.likes,
        score:      m.score
      }));
    this.viewModels.set(summaries);
  }

  onFiltersChange(f: ModelFilters) {
    this.filters.set({ ...f, limit: 10, offset: 0 });
  }

  onTasksChange(tasks: string[]) {
    this.filters.update(cur => ({ ...cur, tasks, offset: 0 }));
  }

  onPageChange(ev: PageEvent) {
    this.filters.update(cur => ({ ...cur, offset: ev.pageIndex * (cur.limit ?? 10) }));
  }
}