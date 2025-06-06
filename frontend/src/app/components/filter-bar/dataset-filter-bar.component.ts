import { Component, EventEmitter, Input, OnInit, Output, SimpleChanges, OnChanges } from '@angular/core';
import { FormBuilder, FormGroup, ReactiveFormsModule, FormsModule } from '@angular/forms';
import { CommonModule } from '@angular/common';

// Angular Material modules
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule }     from '@angular/material/input';
import { MatSelectModule }    from '@angular/material/select';
import { MatIconModule }      from '@angular/material/icon';
import { MatButtonModule }    from '@angular/material/button';
import { MatDatepickerModule } from '@angular/material/datepicker';

import { SortField, SortOrder } from 'app/models/tags';
import { sortFieldOptions } from 'app/models/selectOptionsDatasets';
import {
  datasetLanguageOptions,
  libraryOptions,
  licenceOptions,
  disciplineOptions,
  taskCategoryOptions,
  sizeCategoryOptions,
  modalityOptions,
  formatOptions,
  taskIdsOptions
} from 'app/models/selectOptionsDatasets';

import { DatasetFilters } from 'app/pages/api/datasets-api.service';
import { debounceTime, distinctUntilChanged } from 'rxjs/operators';
import { Subject } from 'rxjs';

interface SelectOption {
  value: string;
  label: string;
}

@Component({
  selector: 'app-dataset-filter-bar',
  standalone: true,
  imports: [
    CommonModule,
    ReactiveFormsModule,
    FormsModule,
    MatFormFieldModule,
    MatInputModule,
    MatSelectModule,
    MatIconModule,
    MatButtonModule,
    MatDatepickerModule,
  ],
  templateUrl: './dataset-filter-bar.component.html',
  styleUrls: ['./filter-bar.component.scss']
})
export class DatasetFilterBarComponent implements OnInit, OnChanges {
  @Input() initialFilters!: DatasetFilters;
  @Input() tasks?: string[];
  @Output() filtersChange = new EventEmitter<DatasetFilters>();

  public searchText$ = new Subject<string>();

  sortFieldOptions: SelectOption[] = sortFieldOptions;
  sortOrderOptions: SelectOption[] = [
    { value: SortOrder.Asc,  label: 'Ascending'  },
    { value: SortOrder.Desc, label: 'Descending' },
  ];

  form!: FormGroup;

  // Full lists (from your selectOptionsDatasets)
  licenceOptions      = licenceOptions;
  libraryOptions      = libraryOptions;
  languageOptions     = datasetLanguageOptions;
  disciplineOptions   = disciplineOptions;
  taskCategoryOptions = taskCategoryOptions;
  sizeCategoryOptions = sizeCategoryOptions;
  modalityOptions     = modalityOptions;
  formatOptions       = formatOptions;
  taskIdsOptions      = taskIdsOptions;

  // Filtered lists for searchable dropdowns
  filteredLicenceOptions    : SelectOption[] = [];
  filteredLibraryOptions    : SelectOption[] = [];
  filteredLanguageOptions   : SelectOption[] = [];

  // Models for inline‐search inputs
  licFilter  = '';
  libFilter  = '';
  langFilter = '';

  constructor(private fb: FormBuilder) {}

  ngOnInit() {
    // Build the form matching DatasetFilters
    this.form = this.fb.group({
      search_text:     [this.initialFilters?.search_text || ''],
      licences:        [this.initialFilters?.licences    || []],
      libraries:       [this.initialFilters?.libraries   || []],
      languages:       [this.initialFilters?.languages   || []],
      disciplines:     [this.initialFilters?.disciplines || []],
      task_categories: [this.initialFilters?.task_categories || []],
      size_categories: [this.initialFilters?.size_categories || []],
      modalities:      [this.initialFilters?.modalities || []],
      formats:         [this.initialFilters?.formats || []],
      tasks_ids:       [this.initialFilters?.tasks_ids || []],
      date_min:        [this.initialFilters?.date_min || null],
      date_max:        [this.initialFilters?.date_max || null],
      downloads_min:   [this.initialFilters?.downloads_min || null],
      downloads_max:   [this.initialFilters?.downloads_max || null],
      likes_min:       [this.initialFilters?.likes_min || null],
      likes_max:       [this.initialFilters?.likes_max || null],
      sort_field:      [this.initialFilters?.sort_field || SortField.RepositoryId],
      sort_order:      [this.initialFilters?.sort_order || SortOrder.Asc],
      limit:           [this.initialFilters?.limit || 10],
      offset:          [this.initialFilters?.offset || 0],
    });

    // Seed the filtered‐lists so inline‐search works
    this.filteredLicenceOptions  = [...this.licenceOptions];
    this.filteredLibraryOptions  = [...this.libraryOptions];
    this.filteredLanguageOptions = [...this.languageOptions];

    // Hook up search_text debounced emitter
    this.searchText$
      .pipe(
        debounceTime(300),
        distinctUntilChanged()
      )
      .subscribe((newValue) => {
        // Update the FormControl without re‐triggering the subscription
        this.form.get('search_text')!.setValue(newValue, { emitEvent: false });
        // Then emit the new filters
        this.emitFilters();
      });
  }

  ngOnChanges(changes: SimpleChanges) {
    if (changes['initialFilters'] && !changes['initialFilters'].firstChange) {
      // Patch all controls when initialFilters changes from outside
      this.form.patchValue({
        search_text:     this.initialFilters.search_text || '',
        licences:        this.initialFilters.licences    || [],
        libraries:       this.initialFilters.libraries   || [],
        languages:       this.initialFilters.languages   || [],
        disciplines:     this.initialFilters.disciplines || [],
        task_categories: this.initialFilters.task_categories || [],
        size_categories: this.initialFilters.size_categories || [],
        modalities:      this.initialFilters.modalities || [],
        formats:         this.initialFilters.formats || [],
        tasks_ids:       this.initialFilters.tasks_ids || [],
        date_min:        this.initialFilters.date_min || null,
        date_max:        this.initialFilters.date_max || null,
        downloads_min:   this.initialFilters.downloads_min || null,
        downloads_max:   this.initialFilters.downloads_max || null,
        likes_min:       this.initialFilters.likes_min || null,
        likes_max:       this.initialFilters.likes_max || null,
        sort_field:      this.initialFilters.sort_field || SortField.RepositoryId,
        sort_order:      this.initialFilters.sort_order || SortOrder.Asc,
        limit:           this.initialFilters.limit || 10,
        offset:          this.initialFilters.offset || 0,
      });
    }
  }

  // ───────────── Inline‐search for dropdowns ────────────────── //

  onLicSelectOpen(opened: boolean) {
    if (opened) {
      this.licFilter = '';
      this.filteredLicenceOptions = [...this.licenceOptions];
    }
  }
  onLibSelectOpen(opened: boolean) {
    if (opened) {
      this.libFilter = '';
      this.filteredLibraryOptions = [...this.libraryOptions];
    }
  }
  onLangSelectOpen(opened: boolean) {
    if (opened) {
      this.langFilter = '';
      this.filteredLanguageOptions = [...this.languageOptions];
    }
  }

  filterLicences() {
    const term = this.licFilter.trim().toLowerCase();
    this.filteredLicenceOptions = this.licenceOptions.filter(
      opt => opt.label.toLowerCase().includes(term)
    );
  }
  filterLibraries() {
    const term = this.libFilter.trim().toLowerCase();
    this.filteredLibraryOptions = this.libraryOptions.filter(
      opt => opt.label.toLowerCase().includes(term)
    );
  }
  filterLanguages() {
    const term = this.langFilter.trim().toLowerCase();
    this.filteredLanguageOptions = this.languageOptions.filter(
      opt => opt.label.toLowerCase().includes(term)
    );
  }

  // ───────────── Emit the filters payload ────────────────── //
  private emitFilters() {
    if (this.form.invalid) {
      return;
    }

    // Extract raw form values
    const raw = this.form.value as {
      search_text: string;
      licences: string[];
      libraries: string[];
      languages: string[];
      disciplines: string[];
      task_categories: string[];
      size_categories: string[];
      modalities: string[];
      formats: string[];
      tasks_ids: string[];
      date_min: any; // eslint-disable-line @typescript-eslint/no-explicit-any
      date_max: any; // eslint-disable-line @typescript-eslint/no-explicit-any
      downloads_min: number | null;
      downloads_max: number | null;
      likes_min: number | null;
      likes_max: number | null;
      sort_field: SortField;
      sort_order: SortOrder;
      limit: number;
      offset: number;
    };

    const payload: DatasetFilters = {};

    if (raw.search_text?.trim()) payload.search_text = raw.search_text.trim();
    if (raw.licences.length)     payload.licences       = raw.licences;
    if (raw.libraries.length)    payload.libraries      = raw.libraries;
    if (raw.languages.length)    payload.languages      = raw.languages;
    if (raw.disciplines.length)  payload.disciplines    = raw.disciplines;
    if (raw.task_categories.length) payload.task_categories = raw.task_categories;
    if (raw.size_categories.length) payload.size_categories = raw.size_categories;
    if (raw.modalities.length)   payload.modalities    = raw.modalities;
    if (raw.formats.length)      payload.formats       = raw.formats;
    if (raw.tasks_ids.length)    payload.tasks_ids     = raw.tasks_ids;

    if (raw.downloads_min != null) payload.downloads_min = raw.downloads_min;
    if (raw.downloads_max != null) payload.downloads_max = raw.downloads_max;
    if (raw.likes_min != null)     payload.likes_min     = raw.likes_min;
    if (raw.likes_max != null)     payload.likes_max     = raw.likes_max;

    if (raw.date_min) {
      // raw.date_min is a MatDatepicker date; convert to ISO string
      const realStart: Date = raw.date_min._d ?? raw.date_min;
      payload.date_min = realStart.toISOString().slice(0, 19);
    }
    if (raw.date_max) {
      const realEnd: Date = raw.date_max._d ?? raw.date_max;
      payload.date_max = realEnd.toISOString().slice(0, 19);
    }

    payload.sort_field = raw.sort_field;
    payload.sort_order = raw.sort_order;
    payload.limit      = raw.limit;
    payload.offset     = raw.offset;

    this.filtersChange.emit(payload);
  }

  // Called when the user clicks “Search” (or presses Enter)
  search() {
    this.emitFilters();
  }

  // ───────────── Reset all filters ────────────────── //
  resetFilters() {
    this.form.reset({
      search_text:     '',
      licences:        [],
      libraries:       [],
      languages:       [],
      disciplines:     [],
      task_categories: [],
      size_categories: [],
      modalities:      [],
      formats:         [],
      tasks_ids:       [],
      date_min:        null,
      date_max:        null,
      downloads_min:   null,
      downloads_max:   null,
      likes_min:       null,
      likes_max:       null,
      sort_field:      SortField.RepositoryId,
      sort_order:      SortOrder.Asc,
      limit:           10,
      offset:          0,
    });

    this.licFilter  = '';
    this.libFilter  = '';
    this.langFilter = '';

    this.filteredLicenceOptions  = [...this.licenceOptions];
    this.filteredLibraryOptions  = [...this.libraryOptions];
    this.filteredLanguageOptions = [...this.languageOptions];

    // Emit an (empty) filters object:
    this.filtersChange.emit(this.form.value as DatasetFilters);
  }
}