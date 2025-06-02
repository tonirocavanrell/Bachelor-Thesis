import { Component, effect, signal, computed, inject } from '@angular/core';
import { NgFor, CommonModule } from '@angular/common';
import { MatPaginatorModule, PageEvent } from '@angular/material/paginator';
import { MatSidenavModule }                    from '@angular/material/sidenav';
import { MatButtonModule }                     from '@angular/material/button';
import { MatIconModule }                       from '@angular/material/icon';

import { TaskFilterComponent }  from '../../components/task-filter/task-filter.component';
import { ModelFilterBarComponent }   from '../../components/filter-bar/model-filter-bar.component';
import { ModelCardComponent, ModelSummary } from '../../components/model-card/model-card.component';
import { ModelResponse, RawModelsResponse } from '../api/models.api';
import { MatProgressBarModule }            from '@angular/material/progress-bar';
import { ModelFilters } from '../api/models-api.service';
import { ModelsApiService } from '../api/models-api.service';
import { ResponsiveService } from 'src/app/services/responsive.service';


@Component({
  selector: 'app-models-page',
  standalone: true,
  imports: [
    TaskFilterComponent, ModelFilterBarComponent, ModelCardComponent,
    CommonModule, NgFor, MatPaginatorModule, MatProgressBarModule, MatSidenavModule,
    MatButtonModule,
    MatIconModule,
  ],
  templateUrl: './models-page.component.html',
  styleUrls:  ['./models-page.component.scss']
})
export class ModelsPageComponent {

  responsiveService = inject(ResponsiveService)
  
  themeSelectorMode = computed(() =>
    this.responsiveService.largeWidth() ? 'side' : 'over'
  );

  drawerOpened = computed(() => this.responsiveService.largeWidth());
  
  public filters = signal<ModelFilters>({ limit:10, offset:0 });
  readonly viewModels = signal<ModelSummary[]>([]);
  readonly loading = signal(false);

  readonly totalCount = signal(0);

  constructor(private api: ModelsApiService) {
    effect(() => {
      const f = this.filters();
      this.loading.set(true);
      this.api.list(f).subscribe({
        next: (resp: RawModelsResponse) => {
          const sums = resp.list_models.map(m => ({
            modelId:   m.model_id,
            createdAt: new Date(m.created_at),
            downloads:  m.downloads,
            likes:      m.likes,
            size:     m.size,
          }));
          this.viewModels.set(sums);
  
          this.totalCount.set(resp.total_count);
  
          this.loading.set(false);
        },
        error: () => this.loading.set(false)
      });
    });
  }

  private processData(data: RawModelsResponse) {
    const summaries: ModelSummary[] = data.list_models.map(m => ({
        modelId:   m.model_id,
        createdAt: m.created_at && !isNaN(Date.parse(m.created_at))
          ? new Date(m.created_at)
          : null,
        downloads:  m.downloads,
        likes:      m.likes,
        size:      m.size
      }));
    this.viewModels.set(summaries);
  }

  onFiltersChange(f: ModelFilters) {
    this.filters.set({ ...f, limit: 10, offset: 0 });
  }
// TODO: Search by name implementation change on backend
  // onNameSearch(name: string) {
  //   // call your name-search endpoint
  //   this.loading.set(true);
  //   this.api.searchByName(name).subscribe(r => {
  //     this.viewModels.set(r.search_results);
  //     this.totalCount.set(r.total_count);
  //     this.loading.set(false);
  //   });
  // }

  onTasksChange(tasks: string[]) {
    this.filters.update(cur => ({ ...cur, tasks, offset: 0 }));
  }

  onPageChange(ev: PageEvent) {
    this.filters.update(cur => ({ ...cur, offset: ev.pageIndex * (cur.limit ?? 10) }));
  }
}