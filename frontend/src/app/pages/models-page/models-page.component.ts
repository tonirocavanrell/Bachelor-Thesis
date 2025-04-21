import { Component, effect, signal, computed } from '@angular/core';
import { NgFor, CommonModule } from '@angular/common';
import { MatPaginatorModule, PageEvent } from '@angular/material/paginator';

import { TaskFilterComponent }  from '../../components/task-filter/task-filter.component';
import { FilterBarComponent }   from '../../components/filter-bar/filter-bar.component';
import { ModelCardComponent, ModelSummary } from '../../components/model-card/model-card.component';
import { ModelsApiService, ModelFilters } from './api/models-api.service';
import { ModelResponse } from './api/models.api';
import { MatProgressBarModule }            from '@angular/material/progress-bar';

export const FAKE_DATA: ModelSummary[] = [
  {
    fullName:   'deeperseek-ai/DeepSeek-R1',
    category:   'Code Generator',
    lastUpdate: new Date('2025/02/21'),
    downloads:  189_000,
    likes:      268,
    score:      93.2
  },
  {
    fullName:   'deeperseek-ai/DeepSeek-R1v2',
    category:   'Code Generator',
    lastUpdate: new Date('2025/01/15'),
    downloads:  145_000,
    likes:      320,
    score:      92.2
  },
  {
    fullName:   'deeperseek-ai/DeepSeek-R1v3',
    category:   'Code Generator',
    lastUpdate: new Date('2025/03/01'),
    downloads:  90_000,
    likes:      280,
    score:      92.0
  }
  // …add as many rows as you like
];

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
      this.api.list(f).subscribe({
        next: (data: ModelResponse[]) => {
          const summaries: ModelSummary[] = data.map(m => ({
            fullName:   m.full_name,
            category:   m.category,
            lastUpdate: new Date(m.last_update),
            downloads:  m.downloads,
            likes:      m.likes,
            score:      m.score
          }));
          this.viewModels.set(summaries);
          this.loading.set(false);
        },
        error: () => this.loading.set(false)
      });
    });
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