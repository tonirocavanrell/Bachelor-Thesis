import { Component, Output, EventEmitter, inject, OnInit } from '@angular/core';
import { FormBuilder, FormGroup, FormsModule, ReactiveFormsModule } from '@angular/forms';
import { CommonModule } from '@angular/common';

// Angular Material modules
import { MatFormFieldModule }   from '@angular/material/form-field';
import { MatInputModule }       from '@angular/material/input';
import { MatSelectModule }      from '@angular/material/select';
import { MatDatepickerModule }  from '@angular/material/datepicker';
import { MatNativeDateModule }  from '@angular/material/core';
import { MatIconModule }        from '@angular/material/icon';
import { MatButtonModule }      from '@angular/material/button';

import { PipelineTag, SortField, SortOrder } from 'src/app/models/tags';
import { debounceTime, distinctUntilChanged } from 'rxjs/operators';
import { 
  sortFieldOptions,
  regionOptions,
  pipelineTagOptions,
  licenseOptions,
  languageModelOptions,
  libraryModelOptions,
  otherOptions,
  datasetOptions
} from 'src/app/models/selectOptionsModels';
import { ModelFilters } from 'src/app/pages/api/models-api.service';

interface SelectOption { value: string; label: string; }

export interface ModelFilterFormValue extends ModelFilters {}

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
  ],
  templateUrl: './model-filter-bar.component.html',
  styleUrls: ['./filter-bar.component.scss']
})
export class ModelFilterBarComponent implements OnInit {
  @Output() filtersChange = new EventEmitter<ModelFilterFormValue>();

  // pickers for sort
  sortFieldOptions = sortFieldOptions;
  sortOrderOptions: SelectOption[] = [
    { value: SortOrder.Asc,  label: 'Ascending'  },
    { value: SortOrder.Desc, label: 'Descending' },
  ];

  form!: FormGroup;

  // full lists
  regionOptions       = regionOptions;
  licenceOptions      = licenseOptions;
  libraryOptions      = libraryModelOptions;
  spokenLanguageOptions = languageModelOptions;
  pipelineTagOptions  = pipelineTagOptions;
  otherTagOptions     = otherOptions;
  otherOptions       = otherOptions;
  datasetOptions     = datasetOptions;

  // filtered copies for the searchable selects
  filteredRegionOptions       : SelectOption[] = [];
  filteredLicenceOptions      : SelectOption[] = [];
  filteredLibraryOptions      : SelectOption[] = [];
  filteredSpokenLangOptions   : SelectOption[] = [];
  filteredPipelineTagsOptions : SelectOption[] = [];
  filteredOtherOptions        : SelectOption[] = [];
  filteredDatasetOptions      : SelectOption[] = [];

  // models for the inline filters
  regionFilter     = '';
  licFilter        = '';
  libFilter        = '';
  spokenLangFilter = '';
  pipelineTagFilter= '';
  otherFilter    = '';
  datasetFilter  = '';

  constructor(private fb: FormBuilder) {}

  ngOnInit() {
    this.form = this.fb.group({
      regions:        [[]],
      licences:       [[]],
      libraries:      [[]],
      languages:      [[]],
      other_tags:     [[]],
      pipeline_tags:  [[]],
      datasets:       [[]],
      date_min:       [null],
      date_max:       [null],
      downloads_min:  [null],
      downloads_max:  [null],
      likes_min:      [null],
      likes_max:      [null],
      sort_field:     [SortField.RepositoryId],
      sort_order:     [SortOrder.Asc],
      limit:          [10],
      offset:         [0],
    });

    // seed the filtered‐lists
    this.filteredRegionOptions     = [...this.regionOptions];
    this.filteredLicenceOptions    = [...this.licenceOptions];
    this.filteredLibraryOptions    = [...this.libraryOptions];
    this.filteredSpokenLangOptions = [...this.spokenLanguageOptions];
    this.filteredPipelineTagsOptions = [...this.pipelineTagOptions];
    this.filteredOtherOptions      = [...this.otherOptions];
    this.filteredDatasetOptions    = [...this.datasetOptions];
  }

  // whenever a panel opens, clear its inline filter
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

  onPipelineOpen(opened: boolean) {
    if (opened) {
      this.pipelineTagFilter = '';
      this.filteredPipelineTagsOptions = [...this.pipelineTagOptions];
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

  // inline‐search logic
  filterRegions() {
    const term = this.regionFilter.toLowerCase();
    this.filteredRegionOptions = this.regionOptions.filter(
      o => o.label.toLowerCase().includes(term)
    );
  }
  filterLicences() {
    const term = this.licFilter.toLowerCase();
    this.filteredLicenceOptions = this.licenceOptions.filter(
      o => o.label.toLowerCase().includes(term)
    );
  }
  filterLibraries() {
    const term = this.libFilter.toLowerCase();
    this.filteredLibraryOptions = this.libraryOptions.filter(
      o => o.label.toLowerCase().includes(term)
    );
  }
  
  filterSpokenLanguages() {
    const term = this.spokenLangFilter.toLowerCase();
    this.filteredSpokenLangOptions = this.spokenLanguageOptions.filter(
      o => o.label.toLowerCase().includes(term)
    );
  }

  filterPipelineTags() {
    const term = this.pipelineTagFilter.toLowerCase();
    this.filteredPipelineTagsOptions = this.pipelineTagOptions.filter(
      o => o.label.toLowerCase().includes(term)
    );
  }

  filterOtherTags() {
    const term = this.otherFilter.toLowerCase();
    this.filteredOtherOptions = this.otherOptions.filter(opt =>
      opt.label.toLowerCase().includes(term)
    );
  }
  filterDatasets() {
    const term = this.datasetFilter.toLowerCase();
    this.filteredDatasetOptions = this.datasetOptions.filter(opt =>
      opt.label.toLowerCase().includes(term)
    );
  }

  // prepare & emit
  search() {
    if (this.form.invalid) return;
    const raw = { ...this.form.value } as any;

    // format dates to YYYY-MM-DDTHH:mm:ss
    if (raw.date_min) raw.date_min = (raw.date_min as Date).toISOString().slice(0,19);
    else delete raw.date_min;
    if (raw.date_max) raw.date_max = (raw.date_max as Date).toISOString().slice(0,19);
    else delete raw.date_max;

    this.filtersChange.emit(raw);
  }

  // reset everything
  resetFilters() {
    this.form.reset({
      regions:        [],
      licences:       [],
      libraries:      [],
      languages:      [],
      other_tags:     [],
      pipeline_tags:  [],
      datasets:       [],
      date_min:       null,
      date_max:       null,
      downloads_min:  null,
      downloads_max:  null,
      likes_min:      null,
      likes_max:      null,
      sort_field:     SortField.RepositoryId,
      sort_order:     SortOrder.Asc,
      limit:          10,
      offset:         0,
    });

    // reset inline filters
    this.regionFilter = this.licFilter = this.libFilter = this.spokenLangFilter = this.datasetFilter = this.pipelineTagFilter = this.otherFilter = '';

    // reset filtered‐lists
    this.filteredRegionOptions     = [...this.regionOptions];
    this.filteredLicenceOptions    = [...this.licenceOptions];
    this.filteredLibraryOptions    = [...this.libraryOptions];
    this.filteredSpokenLangOptions = [...this.spokenLanguageOptions];

    this.filteredPipelineTagsOptions = [...this.pipelineTagOptions];
    this.filteredOtherOptions       = [...this.otherOptions];
    this.filteredDatasetOptions     = [...this.datasetOptions];


    this.filtersChange.emit(this.form.value as ModelFilterFormValue);
  }
}

