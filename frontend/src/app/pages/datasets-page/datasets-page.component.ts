import { Component, effect, signal, computed, inject } from '@angular/core';
import { NgFor, CommonModule } from '@angular/common';
import { MatPaginatorModule, PageEvent } from '@angular/material/paginator';

import { TaskFilterComponent }  from '../../components/task-filter/task-filter.component';
import { DatasetFilterBarComponent }   from '../../components/filter-bar/dataset-filter-bar.component';
import { DatasetCardComponent, DatasetSummary } from '../../components/dataset-card/dataset-card.component';
import { DatasetFilters, DatasetsApiService } from '../api/datasets-api.service';
import { MatProgressBarModule }            from '@angular/material/progress-bar';
import { RawDatasetResponse } from '../api/datasets.api';
import { ResponsiveService } from 'src/app/services/responsive.service';
import { MatSidenavModule } from '@angular/material/sidenav';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';


@Component({
  selector: 'app-datasets-page',
  standalone: true,
  imports: [
    TaskFilterComponent, DatasetFilterBarComponent, DatasetCardComponent,
    CommonModule, NgFor, MatPaginatorModule, MatProgressBarModule, MatSidenavModule,
    MatButtonModule,
    MatIconModule,
  ],
  templateUrl: './datasets-page.component.html',
  styleUrls:  ['./datasets-page.component.scss']
})
export class DatasetPageComponent {

  responsiveService = inject(ResponsiveService)
    
  themeSelectorMode = computed(() =>
    this.responsiveService.largeWidth() ? 'side' : 'over'
  );

  drawerOpened = computed(() => this.responsiveService.largeWidth());

  public filters = signal<DatasetFilters>({ 
    limit:       10,
    offset:      0
  });
  readonly viewDatasets = signal<DatasetSummary[]>([]);
  readonly loading = signal(false);

  readonly totalCount = signal(0);

  constructor(private api: DatasetsApiService) {
    effect(() => {
      const f = this.filters();
      this.loading.set(true);
      this.api.list(f).subscribe({
        next: (resp: RawDatasetResponse) => {
          const sums = resp.list_datasets.map(m => ({
            datasetId:   m.dataset_id,
            createdAt: new Date(m.created_at),
            downloads:  m.downloads,
            likes:      m.likes,
            author:     m.author,
          }));
          this.viewDatasets.set(sums);
  
          this.totalCount.set(resp.total_count);
  
          this.loading.set(false);
        },
        error: () => this.loading.set(false)
      });
    });
  }

  private processData(data: any[]) { // eslint-disable-line @typescript-eslint/no-explicit-any
    const summaries: DatasetSummary[] = data
      .map(m => ({
        datasetId:   m.dataset_id,
        author:   m.author,
        createdAt: m.created_at && !isNaN(Date.parse(m.created_at))
          ? new Date(m.created_at)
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