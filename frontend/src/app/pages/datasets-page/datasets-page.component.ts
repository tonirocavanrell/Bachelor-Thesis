import { Component, effect, signal, computed } from '@angular/core';
import { NgFor, CommonModule } from '@angular/common';
import { MatPaginatorModule, PageEvent } from '@angular/material/paginator';

import { TaskFilterComponent }  from '../../components/task-filter/task-filter.component';
import { FilterBarComponent }   from '../../components/filter-bar/filter-bar.component';
import { DatasetCardComponent, DatasetSummary } from '../../components/dataset-card/dataset-card.component';
import { DatasetsApiService, DatasetFilters } from '../api/datasets-api.service';
import { MatProgressBarModule }            from '@angular/material/progress-bar';


@Component({
  selector: 'app-datasets-page',
  standalone: true,
  imports: [
    TaskFilterComponent, FilterBarComponent, DatasetCardComponent,
    CommonModule, NgFor, MatPaginatorModule, MatProgressBarModule
  ],
  templateUrl: './datasets-page.component.html',
  styleUrls:  ['./datasets-page.component.scss']
})
export class DatasetPageComponent {
  public filters = signal<DatasetFilters>({ limit:10, offset:0 });
  readonly viewDatasets = signal<DatasetSummary[]>([]);
  readonly loading = signal(false);

  readonly totalCount = signal(0);

  constructor(private api: DatasetsApiService) {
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
    const summaries: DatasetSummary[] = data
      .map(m => ({
        fullName:   m.dataset_id,
        category:   m.category,
        lastUpdate: m.last_update && !isNaN(Date.parse(m.last_update))
          ? new Date(m.last_update)
          : null,
        downloads:  m.downloads,
        likes:      m.likes,
      }));
    this.viewDatasets.set(summaries);
  }

  onFiltersChange(f: DatasetFilters) {
    this.filters.set({ ...f, limit: 10, offset: 0 });
  }

  onTasksChange(tasks: string[]) {
    this.filters.update(cur => ({ ...cur, tasks, offset: 0 }));
  }

  onPageChange(ev: PageEvent) {
    this.filters.update(cur => ({ ...cur, offset: ev.pageIndex * (cur.limit ?? 10) }));
  }
}