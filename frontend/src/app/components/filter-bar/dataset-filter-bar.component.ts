import {
  Component,
  Input,
  Output,
  EventEmitter,
  OnInit,
  OnChanges,
  SimpleChanges
} from '@angular/core';
import {
  FormBuilder,
  FormGroup,
  Validators,
  AbstractControl,
  ValidationErrors
} from '@angular/forms';
import { CommonModule } from '@angular/common';
import { ReactiveFormsModule, FormsModule } from '@angular/forms';

// Angular Material modules
import { MatFormFieldModule }    from '@angular/material/form-field';
import { MatInputModule }       from '@angular/material/input';
import { MatSelectModule }      from '@angular/material/select';
import { MatIconModule }        from '@angular/material/icon';
import { MatButtonModule }      from '@angular/material/button';
import { MatDatepickerModule }  from '@angular/material/datepicker';
import { MatNativeDateModule }  from '@angular/material/core';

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

interface SelectOption { value: string; label: string; }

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
    MatNativeDateModule
  ],
  templateUrl: './dataset-filter-bar.component.html',
  styleUrls: ['./filter-bar.component.scss']
})
export class DatasetFilterBarComponent implements OnInit, OnChanges {
  @Input() initialFilters!: DatasetFilters;
  @Input() tasks?: string[];
  @Output() filtersChange = new EventEmitter<DatasetFilters>();

  public searchText$ = new Subject<string>();
  public today: Date = new Date();

  sortFieldOptions: SelectOption[] = sortFieldOptions;
  sortOrderOptions: SelectOption[] = [
    { value: SortOrder.Asc,  label: 'Ascending'  },
    { value: SortOrder.Desc, label: 'Descending' },
  ];

  form!: FormGroup;

  // Full lists (from selectOptionsDatasets)
  licenceOptions      = licenceOptions;
  libraryOptions      = libraryOptions;
  languageOptions     = datasetLanguageOptions;
  disciplineOptions   = disciplineOptions;
  taskCategoryOptions = taskCategoryOptions;
  sizeCategoryOptions = sizeCategoryOptions;
  modalityOptions     = modalityOptions;
  formatOptions       = formatOptions;
  taskIdsOptions      = taskIdsOptions;

  // Filtered lists for inline search
  filteredLicenceOptions    : SelectOption[] = [];
  filteredLibraryOptions    : SelectOption[] = [];
  filteredLanguageOptions   : SelectOption[] = [];

  // Inline‐search models
  licFilter  = '';
  libFilter  = '';
  langFilter = '';

  constructor(private fb: FormBuilder) {}

  ngOnInit() {
    // Build the form, matching DatasetFilters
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
      date_max:        [
        this.initialFilters?.date_max || null,
        [this.maxTodayValidator.bind(this)]
      ],
      downloads_min:   [
        this.initialFilters?.downloads_min || null,
        [Validators.min(0)]
      ],
      downloads_max:   [
        this.initialFilters?.downloads_max || null,
        [Validators.min(0)]
      ],
      likes_min:       [
        this.initialFilters?.likes_min || null,
        [Validators.min(0)]
      ],
      likes_max:       [
        this.initialFilters?.likes_max || null,
        [Validators.min(0)]
      ],
      sort_field:      [this.initialFilters?.sort_field || SortField.RepositoryId],
      sort_order:      [this.initialFilters?.sort_order || SortOrder.Asc],
      limit:           [this.initialFilters?.limit || 10],
      offset:          [this.initialFilters?.offset || 0],
    });

    // Seed filtered lists
    this.filteredLicenceOptions  = [...this.licenceOptions];
    this.filteredLibraryOptions  = [...this.libraryOptions];
    this.filteredLanguageOptions = [...this.languageOptions];

    this.searchText$
      .pipe(
        debounceTime(300),
        distinctUntilChanged()
      )
      .subscribe((newValue) => {
        this.form.get('search_text')!.setValue(newValue, { emitEvent: false });
        this.emitFilters();
      });
  }

  ngOnChanges(changes: SimpleChanges) {
    if (changes['initialFilters'] && !changes['initialFilters'].firstChange) {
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

  // Custom validator for date_max: must be ≤ today
  // Prevent user from selecting a future date in date_max
  maxTodayValidator(control: AbstractControl): ValidationErrors | null {
    const raw = control.value;
    if (!raw) {
      return null;
    }

    // coerce into a real Date
    const picked = raw instanceof Date ? raw : new Date(raw);
    if (isNaN(picked.getTime())) {
      return null;
    }

    const selected = new Date(
      picked.getFullYear(),
      picked.getMonth(),
      picked.getDate()
    );
    const now = new Date();
    const todayOnly = new Date(
      now.getFullYear(),
      now.getMonth(),
      now.getDate()
    );

    return selected > todayOnly
      ? { maxToday: { actual: picked, allowed: todayOnly } }
      : null;
  }

  preventMinus(event: KeyboardEvent) {
    if (event.key === '-') {
      event.preventDefault();
    }
  }

  // Prevent anything but digits, backspace, arrow keys, etc.
  preventNonDigits(event: KeyboardEvent) {
    const allowedKeys = [
      'Backspace',
      'Tab',
      'ArrowLeft',
      'ArrowRight',
      'Delete',
    ];
    if (allowedKeys.includes(event.key)) {
      return;
    }
    if (!/^\d$/.test(event.key)) {
      event.preventDefault();
    }
  }

  // Inline‐search handlers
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

  // Emit the filters payload
  private emitFilters() {
    if (this.form.invalid) return;

    const raw = this.form.value as any; // eslint-disable-line @typescript-eslint/no-explicit-any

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

    const normalize = (v: any): string | undefined => { // eslint-disable-line @typescript-eslint/no-explicit-any
      if (v == null) return undefined;
      const d = v instanceof Date ? v : new Date(v);
      if (isNaN(d.getTime())) return undefined;
      return d.toISOString().slice(0, 19);
    };

    const minIso = normalize(raw.date_min);
    const maxIso = normalize(raw.date_max);

    if (minIso) {
      payload.date_min = minIso;
    }
    if (maxIso) {
      payload.date_max = maxIso;
    }

    payload.sort_field = raw.sort_field;
    payload.sort_order = raw.sort_order;
    payload.limit      = raw.limit;
    payload.offset     = raw.offset;

    this.filtersChange.emit(payload);
  }

  // Called when the user clicks “Search”
  search() {
    this.emitFilters();
  }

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

    this.filtersChange.emit(this.form.value as DatasetFilters);
  }
}
