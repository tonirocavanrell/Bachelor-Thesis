import { Component, effect, signal, computed, inject } from '@angular/core';
import { NgFor, CommonModule } from '@angular/common';
import { MatPaginatorModule, PageEvent } from '@angular/material/paginator';
import { MatSidenavModule } from '@angular/material/sidenav';
import { MatButtonModule }  from '@angular/material/button';
import { MatIconModule }    from '@angular/material/icon';
import { MatProgressBarModule } from '@angular/material/progress-bar';

import { TaskFilterComponent }             from 'src/app/components/task-filter/task-filter.component';
import { ModelCardComponent, ModelSummary } from 'src/app/components/model-card/model-card.component';
import { ModelFilters, ModelsApiService }  from '../api/models-api.service';
import { ResponsiveService } from 'src/app/services/responsive.service';
import { SortField, SortOrder } from 'src/app/models/tags';
import { ModelFilterBarComponent } from 'src/app/components/filter-bar/model-filter-bar.component';
import { RawModelsResponse } from '../api/models.api';

@Component({
  selector: 'app-models-page',
  standalone: true,
  imports: [
    CommonModule,
    NgFor,
    MatPaginatorModule,
    MatProgressBarModule,
    MatSidenavModule,
    MatButtonModule,
    MatIconModule,
    TaskFilterComponent,
    ModelFilterBarComponent,
    ModelCardComponent
  ],
  templateUrl: './models-page.component.html',
  styleUrls: ['./models-page.component.scss']
})
export class ModelsPageComponent {
  responsiveService = inject(ResponsiveService);

  themeSelectorMode = computed(() =>
    this.responsiveService.largeWidth() ? 'side' : 'over'
  );
  drawerOpened = computed(() => this.responsiveService.largeWidth());

  // The single source of truth for filters
  public filters = signal<ModelFilters>({ limit: 10, offset: 0 });

  // View‐models, total count, and loading state all come from signals
  readonly viewModels = signal<ModelSummary[]>([]);
  readonly loading = signal(false);
  readonly totalCount = signal(0);

  constructor(private api: ModelsApiService) {
    // Whenever filters() changes, re-fetch from the API
    effect(() => {
      const f = this.filters();
      this.loading.set(true);

      this.api.list(f).subscribe({
        next: (resp: RawModelsResponse) => {
          const sums = resp.list_models.map(m => ({
            modelId:   m.model_id,
            createdAt: new Date(m.created_at),
            downloads: m.downloads,
            likes:     m.likes,
            size:      m.size,
          }));
          this.viewModels.set(sums);
          this.totalCount.set(resp.total_count);
          this.loading.set(false);
        },
        error: () => {
          this.loading.set(false);
        }
      });
    });
  }

  onFiltersChange(f: ModelFilters) {
    // Merge in new “other” filters and reset pagination to the first page
    this.filters.update(current => ({
      ...current,
      ...f, limit: current.limit ?? 10, offset: 0 }));
  }

  onTasksChange(tasks: string[]) {
    // Update the “tasks” field in filters and reset offset
    this.filters.update(cur => ({ ...cur, tasks, offset: 0 }));
  }

  onPageChange(ev: PageEvent) {
    // Adjust the offset based on the page index & current limit
    this.filters.update(cur => ({
      ...cur,
      offset: ev.pageIndex * (cur.limit ?? 10)
    }));
  }

  exportAllFiltersAsCsv() {
    const f = this.filters();
    this.api.exportCsv(f).subscribe({
      next: (blob: Blob) => {
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = 'models_filtered.csv';
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        window.URL.revokeObjectURL(url);
      },
      error: (err) => {
        console.error('Error exporting CSV', err);
      }
    });
  }
}
