import { Component, EventEmitter, OnInit, Output } from '@angular/core';
import { FormBuilder, FormGroup, FormsModule, ReactiveFormsModule, Validators } from '@angular/forms';
import { CommonModule } from '@angular/common';

// Angular Material modules
import { MatFormFieldModule }  from '@angular/material/form-field';
import { MatInputModule }      from '@angular/material/input';
import { MatSelectModule }     from '@angular/material/select';
import { MatIconModule }       from '@angular/material/icon';
import { MatButtonModule }     from '@angular/material/button';
import { MatDatepickerModule }  from '@angular/material/datepicker';
import { SortField, SortOrder } from 'src/app/models/tags';
import { sortFieldOptions } from 'src/app/models/selectOptionsDatasets';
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
} from 'src/app/models/selectOptionsDatasets';

import { DatasetFilters } from 'src/app/pages/api/datasets-api.service';

interface SelectOption {
  value: string;
  label: string;
}

export interface DatasetFilterFormValue extends DatasetFilters {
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
export class DatasetFilterBarComponent implements OnInit {
  @Output() filtersChange = new EventEmitter<DatasetFilterFormValue>();
  sortFieldOptions = sortFieldOptions;
  sortOrderOptions: SelectOption[] = [
    { value: SortOrder.Asc,  label: 'Ascending'  },
    { value: SortOrder.Desc, label: 'Descending' },
  ];

  form!: FormGroup;

  // full lists
  licenceOptions        = licenceOptions;
  libraryOptions        = libraryOptions;
  languageOptions       = datasetLanguageOptions;
  disciplineOptions     = disciplineOptions;
  taskCategoryOptions   = taskCategoryOptions;
  sizeCategoryOptions   = sizeCategoryOptions;
  modalityOptions       = modalityOptions;
  formatOptions         = formatOptions;
  taskIdsOptions        = taskIdsOptions;

  // filtered lists
  filteredLicenceOptions    : SelectOption[] = [];
  filteredLibraryOptions    : SelectOption[] = [];
  filteredLanguageOptions   : SelectOption[] = [];

  // filter-input models
  licFilter = '';
  libFilter = '';
  langFilter = '';

  // for sorting / paging if you wire them up later
  constructor(private fb: FormBuilder) {}

  ngOnInit() {
    this.form = this.fb.group({
      licences:        [[]],
      libraries:       [[]],
      languages:       [[]],
      disciplines:     [[]],
      task_categories: [[]],
      size_categories: [[]],
      modalities:      [[]],
      formats:         [[]],
      tasks_ids:       [[]],
      tasks:           [[]],
      date_min:     [],
      date_max:     [],
      downloads_min: [],
      downloads_max: [],
      likes_min:     [],
      likes_max:     [],
      sort_field:      [SortField.RepositoryId],
      sort_order:      [SortOrder.Asc],
      limit:           [10],
      offset:          [0],
    });

    // seed the filtered-lists
    this.filteredLicenceOptions  = [...this.licenceOptions];
    this.filteredLibraryOptions  = [...this.libraryOptions];
    this.filteredLanguageOptions = [...this.languageOptions];
  }

  // when each panel opens, clear its filter and reset full list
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

  // filtering logic for each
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

  // fire off the new filters when user clicks “Search”
  search() {
    if (this.form.invalid) { return; }
    const raw = this.form.value as any;
    if (raw.date_min) raw.date_min = raw.date_min.toISOString().slice(0, 19);
    else {
      delete raw.date_min;
    }
    if (raw.date_max) raw.date_max = raw.date_max.toISOString().slice(0, 19);
    else {
      delete raw.date_max;
    }
    console.log(raw.date_min)
    this.filtersChange.emit(raw);
  }

  resetFilters() {
    this.form.reset({
      licences:        [],
      libraries:       [],
      languages:       [],
      disciplines:     [],
      task_categories: [],
      size_categories: [],
      modalities:      [],
      formats:         [],
      tasks_ids:       [],
      tasks:           [],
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

    this.licFilter = '';
    this.libFilter = '';
    this.langFilter = '';

    this.filteredLicenceOptions  = [...this.licenceOptions];
    this.filteredLibraryOptions  = [...this.libraryOptions];
    this.filteredLanguageOptions = [...this.languageOptions];

    this.filtersChange.emit(this.form.value as DatasetFilterFormValue);
  }

}
