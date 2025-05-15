import { Component, Output, EventEmitter, inject, OnInit } from '@angular/core';
import { FormBuilder, FormGroup, ReactiveFormsModule } from '@angular/forms';
import { CommonModule } from '@angular/common';

// Angular Material modules
import { MatFormFieldModule }   from '@angular/material/form-field';
import { MatInputModule }       from '@angular/material/input';
import { MatSelectModule }      from '@angular/material/select';
import { MatDatepickerModule }  from '@angular/material/datepicker';
import { MatNativeDateModule }  from '@angular/material/core';
import { MatIconModule }        from '@angular/material/icon';
import { MatButtonModule }      from '@angular/material/button';

import { SortField, SortOrder } from 'src/app/models/tags';
import { debounceTime, distinctUntilChanged } from 'rxjs/operators';

export interface DatasetFilterFormValue {
  // General
  licences:        string[];
  libraries:       string[];
  languages:       string[];
  disciplines:     string[];
  task_categories: string[];
  size_categories: string[];
  modalities:      string[];
  formats:         string[];
  tasks_ids:       string[];
  tasks:           string[];

  // Ranges
  createdRange:    { start: Date | null; end: Date | null };
  minDownloads:    number | null;
  maxDownloads:    number | null;
  minLikes:        number | null;
  maxLikes:        number | null;

  // Sorting
  sort_field:      SortField;
  sort_order:      SortOrder;

  // Pagination
  limit:           number;
  offset:          number;
}

@Component({
  selector: 'app-dataset-filter-bar',
  standalone: true,
  imports: [
    CommonModule,
    ReactiveFormsModule,
    MatFormFieldModule,
    MatInputModule,
    MatSelectModule,
    MatDatepickerModule,
    MatNativeDateModule,
    MatIconModule,
    MatButtonModule,
  ],
  templateUrl: './dataset-filter-bar.component.html',
  styleUrls: ['./filter-bar.component.scss']
})
export class DatasetFilterBarComponent implements OnInit {
  private fb = inject(FormBuilder);

  @Output() filtersChange      = new EventEmitter<DatasetFilterFormValue>();
  @Output() searchTextChange   = new EventEmitter<string>();

  // Option lists
  licenceOptions       = ['MIT','Apache-2.0','GPL-3.0'];
  libraryOptions       = ['numpy','react','express'];
  languageOptions      = ['en','eu','es','fon'];
  disciplineOptions    = ['vision','nlp','audio','tabular'];
  taskCategoryOptions  = ['classification','regression','generation'];
  sizeCategoryOptions  = ['small','medium','large'];
  modalityOptions      = ['image','text','audio','multi-modal'];
  formatOptions        = ['csv','json','parquet'];
  datasetIdOptions     = ['imagenet','cifar10','mnist'];
  sortFieldOptions     = Object.values(SortField);
  sortOrderOptions     = Object.values(SortOrder);

  form: FormGroup = this.fb.group({
    searchText:    [''],

    licences:      [[]],
    libraries:     [[]],
    languages:     [[]],
    disciplines:   [[]],
    task_categories: [[]],
    size_categories: [[]],
    modalities:      [[]],
    formats:         [[]],
    tasks_ids:       [[]],
    tasks:           [[]],

    createdRange: this.fb.group({
      start: [null],
      end:   [null],
    }),

    minDownloads: [null],
    maxDownloads: [null],
    minLikes:     [null],
    maxLikes:     [null],

    sort_field: [SortField.RepositoryId],
    sort_order: [SortOrder.Asc],

    limit:  [10],
    offset: [0],
  });

  ngOnInit() {
    this.form.get('searchText')!
      .valueChanges
      .pipe(debounceTime(300), distinctUntilChanged())
      .subscribe(text => this.searchTextChange.emit(text));
  }

  search() {
    if (this.form.invalid) {
      return;
    }

    const v = this.form.value as any;
    const created = {
      start: v.createdRange.start as Date | null,
      end:   v.createdRange.end   as Date | null
    };

    this.filtersChange.emit({
      licences:        v.licences,
      libraries:       v.libraries,
      languages:       v.languages,
      disciplines:     v.disciplines,
      task_categories: v.task_categories,
      size_categories: v.size_categories,
      modalities:      v.modalities,
      formats:         v.formats,
      tasks_ids:       v.tasks_ids,
      tasks:           v.tasks,

      createdRange:    created,
      minDownloads:    v.minDownloads,
      maxDownloads:    v.maxDownloads,
      minLikes:        v.minLikes,
      maxLikes:        v.maxLikes,

      sort_field:      v.sort_field,
      sort_order:      v.sort_order,

      limit:           v.limit,
      offset:          v.offset,
    });
  }
}
