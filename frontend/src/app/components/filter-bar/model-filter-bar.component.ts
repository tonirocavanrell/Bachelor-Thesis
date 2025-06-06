import { Component, Input, Output, EventEmitter, OnInit, OnChanges, SimpleChanges } from '@angular/core';
import { FormBuilder, FormGroup, ReactiveFormsModule, FormsModule } from '@angular/forms';
import { CommonModule } from '@angular/common';

// Angular Material modules
import { MatFormFieldModule }   from '@angular/material/form-field';
import { MatInputModule }       from '@angular/material/input';
import { MatSelectModule }      from '@angular/material/select';
import { MatDatepickerModule }  from '@angular/material/datepicker';
import { MatNativeDateModule }  from '@angular/material/core';
import { MatIconModule }        from '@angular/material/icon';
import { MatButtonModule }      from '@angular/material/button';

import { SortField, SortOrder } from 'app/models/tags';
import {
  sortFieldOptions,
  regionOptions,
  licenseOptions,
  languageModelOptions,
  libraryModelOptions,
  otherOptions,
  datasetOptions
} from 'app/models/selectOptionsModels';

import { ModelFilters, ModelsApiService } from 'app/pages/api/models-api.service';
import { debounceTime, distinctUntilChanged } from 'rxjs/operators';
import { Subject } from 'rxjs';

interface SelectOption { value: string; label: string; }

@Component({
  selector: 'app-model-filter-bar',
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
    MatNativeDateModule,
  ],
  templateUrl: './model-filter-bar.component.html',
  styleUrls: ['./filter-bar.component.scss']
})
export class ModelFilterBarComponent implements OnInit, OnChanges {
  @Input() initialFilters!: ModelFilters;
  @Input() tasks?: string[];                     // Nuevo Input para recibir tareas
  @Output() filtersChange = new EventEmitter<ModelFilters>();

  public  searchText$ = new Subject<string>();

  form!: FormGroup;

  // Dropdown options
  sortFieldOptions = sortFieldOptions;
  sortOrderOptions: SelectOption[] = [
    { value: SortOrder.Asc,  label: 'Ascending'  },
    { value: SortOrder.Desc, label: 'Descending' },
  ];

  regionOptions         = regionOptions;
  licenceOptions        = licenseOptions;
  libraryOptions        = libraryModelOptions;
  spokenLanguageOptions = languageModelOptions;
  otherOptions          = otherOptions;
  datasetOptions        = datasetOptions;

  // For searchable dropdowns (if you want an inline filter)
  filteredRegionOptions       : SelectOption[] = [];
  filteredLicenceOptions      : SelectOption[] = [];
  filteredLibraryOptions      : SelectOption[] = [];
  filteredSpokenLangOptions   : SelectOption[] = [];
  filteredOtherOptions        : SelectOption[] = [];
  filteredDatasetOptions      : SelectOption[] = [];

  // Models for inline‐search inputs
  regionFilter     = '';
  licFilter        = '';
  libFilter        = '';
  spokenLangFilter = '';
  otherFilter      = '';
  datasetFilter    = '';

  constructor(
    private fb: FormBuilder,
    private modelsApi: ModelsApiService
  ) {}

  ngOnInit() {
    // Build the form, matching the ModelFilters interface (menos “tasks”)
    this.form = this.fb.group({
      search_text:   [this.initialFilters?.search_text || ''],
      regions:       [this.initialFilters?.regions     || []],
      licences:      [this.initialFilters?.licences    || []],
      libraries:     [this.initialFilters?.libraries   || []],
      languages:     [this.initialFilters?.languages   || []],
      other_tags:    [this.initialFilters?.other_tags  || []],
      datasets:      [this.initialFilters?.datasets    || []],
      date_min:      [this.initialFilters?.date_min    || null],
      date_max:      [this.initialFilters?.date_max    || null],
      downloads_min: [this.initialFilters?.downloads_min || null],
      downloads_max: [this.initialFilters?.downloads_max || null],
      likes_min:     [this.initialFilters?.likes_min   || null],
      likes_max:     [this.initialFilters?.likes_max   || null],
      sort_field:     [this.initialFilters?.sort_field   || SortField.RepositoryId],
      sort_order:     [this.initialFilters?.sort_order   || SortOrder.Asc],
      limit:         [this.initialFilters?.limit       || 10],
      offset:        [this.initialFilters?.offset      || 0],
    });

    // Seed the “filtered” arrays so inline‐search works
    this.filteredRegionOptions       = [...this.regionOptions];
    this.filteredLicenceOptions      = [...this.licenceOptions];
    this.filteredLibraryOptions      = [...this.libraryOptions];
    this.filteredSpokenLangOptions   = [...this.spokenLanguageOptions];
    this.filteredOtherOptions        = [...this.otherOptions];
    this.filteredDatasetOptions      = [...this.datasetOptions];

    this.searchText$
    .pipe(
      debounceTime(300),
      distinctUntilChanged()
    )
    .subscribe((newValue) => {
      // Update the FormControl in case we need it elsewhere
      this.form.get('search_text')!.setValue(newValue, { emitEvent: false });
      // Now call submitFilters() exactly once per distinct change
      this.submitFilters();
    });
  }

  ngOnChanges(changes: SimpleChanges) {
    // Cuando cambian los initialFilters, parcheamos el form
    if (changes['initialFilters'] && !changes['initialFilters'].firstChange) {
      this.form.patchValue({
        search_text:   this.initialFilters.search_text || '',
        regions:       this.initialFilters.regions    || [],
        licences:      this.initialFilters.licences   || [],
        libraries:     this.initialFilters.libraries  || [],
        languages:     this.initialFilters.languages  || [],
        other_tags:    this.initialFilters.other_tags || [],
        datasets:      this.initialFilters.datasets   || [],
        date_min:      this.initialFilters.date_min   || null,
        date_max:      this.initialFilters.date_max   || null,
        downloads_min: this.initialFilters.downloads_min || null,
        downloads_max: this.initialFilters.downloads_max || null,
        likes_min:     this.initialFilters.likes_min  || null,
        likes_max:     this.initialFilters.likes_max  || null,
        sort_field:     this.initialFilters.sort_field  || SortField.RepositoryId,
        sort_order:     this.initialFilters.sort_order  || SortOrder.Asc,
        limit:         this.initialFilters.limit      || 10,
        offset:        this.initialFilters.offset     || 0,
      });
    }
  }

  // ───────────── Inline‐search para dropdowns ────────────────── //

  onRegionOpen(opened: boolean) {
    if (opened) {
      this.regionFilter = '';
      this.filteredRegionOptions = [...this.regionOptions];
    }
  }
  onLicOpen(opened: boolean) {
    if (opened) {
      this.licFilter = '';
      this.filteredLicenceOptions = [...this.licenceOptions];
    }
  }
  onLibOpen(opened: boolean) {
    if (opened) {
      this.libFilter = '';
      this.filteredLibraryOptions = [...this.libraryOptions];
    }
  }
  onSpokenOpen(opened: boolean) {
    if (opened) {
      this.spokenLangFilter = '';
      this.filteredSpokenLangOptions = [...this.spokenLanguageOptions];
    }
  }
  onOtherOpen(opened: boolean) {
    if (opened) {
      this.otherFilter = '';
      this.filteredOtherOptions = [...this.otherOptions];
    }
  }
  onDatasetOpen(opened: boolean) {
    if (opened) {
      this.datasetFilter = '';
      this.filteredDatasetOptions = [...this.datasetOptions];
    }
  }

  filterRegions() {
    const term = this.regionFilter.toLowerCase();
    this.filteredRegionOptions = this.regionOptions.filter(o =>
      o.label.toLowerCase().includes(term)
    );
  }
  filterLicences() {
    const term = this.licFilter.toLowerCase();
    this.filteredLicenceOptions = this.licenceOptions.filter(o =>
      o.label.toLowerCase().includes(term)
    );
  }
  filterLibraries() {
    const term = this.libFilter.toLowerCase();
    this.filteredLibraryOptions = this.libraryOptions.filter(o =>
      o.label.toLowerCase().includes(term)
    );
  }
  filterSpokenLanguages() {
    const term = this.spokenLangFilter.toLowerCase();
    this.filteredSpokenLangOptions = this.spokenLanguageOptions.filter(o =>
      o.label.toLowerCase().includes(term)
    );
  }
  filterOtherTags() {
    const term = this.otherFilter.toLowerCase();
    this.filteredOtherOptions = this.otherOptions.filter(o =>
      o.label.toLowerCase().includes(term)
    );
  }
  filterDatasets() {
    const term = this.datasetFilter.toLowerCase();
    this.filteredDatasetOptions = this.datasetOptions.filter(o =>
      o.label.toLowerCase().includes(term)
    );
  }


  submitFilters() {
    if (this.form.invalid) return;
    const raw = { ...this.form.value } as any; // eslint-disable-line @typescript-eslint/no-explicit-any

    if (raw.date_min) {
      raw.date_min = (raw.date_min as Date).toISOString().slice(0, 19);
    } else {
      delete raw.date_min;
    }
    if (raw.date_max) {
      raw.date_max = (raw.date_max as Date).toISOString().slice(0, 19);
    } else {
      delete raw.date_max;
    }

    this.filtersChange.emit(raw);
  }

  // ───────────── Export CSV ────────────────── //

  exportCsv() {
    if (this.form.invalid) return;
    const raw = { ...this.form.value } as any; // eslint-disable-line @typescript-eslint/no-explicit-any

    // Normalize date_min
    if (raw.date_min) {
      // If it’s not already a Date, try building a Date
      let maybeDate = raw.date_min;
      if (!(maybeDate instanceof Date)) {
        maybeDate = new Date(maybeDate);
      }
      // Now that maybeDate is a Date, format to ISO (no timezone) or slice if needed
      raw.date_min = maybeDate.toISOString().slice(0, 19);
    } else {
      delete raw.date_min;
    }

    // Normalize date_max
    if (raw.date_max) {
      let maybeDate = raw.date_max;
      if (!(maybeDate instanceof Date)) {
        maybeDate = new Date(maybeDate);
      }
      raw.date_max = maybeDate.toISOString().slice(0, 19);
    } else {
      delete raw.date_max;
    }

    // If tasks were passed in from @Input()
    if (this.tasks && this.tasks.length > 0) {
      raw.tasks = [...this.tasks];
    }

    this.modelsApi.exportCsv(raw).subscribe({
      next: (blob: Blob) => {
        const downloadUrl = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = downloadUrl;
        a.download = 'models_with_tasks_and_tags.csv';
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        window.URL.revokeObjectURL(downloadUrl);
      },
      error: (err) => {
        console.error('Error exporting CSV', err);
      }
    });
  }

  // ───────────── Resetear todos los “otros” filtros ────────────────── //

  resetFilters() {
    this.form.reset({
      search_text:   '',
      regions:       [],
      licences:      [],
      libraries:     [],
      languages:     [],
      other_tags:    [],
      datasets:      [],
      date_min:      null,
      date_max:      null,
      downloads_min: null,
      downloads_max: null,
      likes_min:     null,
      likes_max:     null,
      sort_field:     SortField.RepositoryId,
      sort_order:     SortOrder.Asc,
      limit:         10,
      offset:        0,
    });

    // Limpiar inputs de búsqueda interna
    this.regionFilter     = '';
    this.licFilter        = '';
    this.libFilter        = '';
    this.spokenLangFilter = '';
    this.otherFilter      = '';
    this.datasetFilter    = '';

    // Resetear arrays filtrados
    this.filteredRegionOptions       = [...this.regionOptions];
    this.filteredLicenceOptions      = [...this.licenceOptions];
    this.filteredLibraryOptions      = [...this.libraryOptions];
    this.filteredSpokenLangOptions   = [...this.spokenLanguageOptions];
    this.filteredOtherOptions        = [...this.otherOptions];
    this.filteredDatasetOptions      = [...this.datasetOptions];

    // Emitir filtros vacíos
    this.filtersChange.emit(this.form.value as ModelFilters);
  }
}
