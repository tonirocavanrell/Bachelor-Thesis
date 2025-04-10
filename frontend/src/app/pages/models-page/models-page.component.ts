import { CommonModule } from '@angular/common';
import { Component, CUSTOM_ELEMENTS_SCHEMA, OnInit } from '@angular/core';
import { FormsModule } from '@angular/forms';

interface ModelItem {
  name: string;
  lastUpdate: string;
  commits: string;
  score: number;
}

@Component({
  selector: 'app-models-page',
  templateUrl: './models-page.component.html',
  styleUrls: ['./models-page.component.scss'],
  imports: [FormsModule, CommonModule],
  schemas: [CUSTOM_ELEMENTS_SCHEMA],
})
export class ModelsPageComponent implements OnInit {
  
  // Example search/filter properties:
  repositoryName: string = '';
  dateFrom: string = '';
  dateTo: string = '';
  licenseType: string = '';
  language: string = '';
  commitsRange: number | null = null;

  // Example data for displaying model results (mock data).
  // Normally, you'd fetch this from a service (e.g., ModelsService).
  models: ModelItem[] = [
    { name: 'deeperseek-ai/DeepSeek-R1',  lastUpdate: '21/02/2025', commits: '100K + 298', score: 93.2 },
    { name: 'deeperseek-ai/DeepSeek-R1v2', lastUpdate: '15/01/2025', commits: '95K + 320',  score: 92.9 },
    { name: 'deeperseek-ai/DeepSeek-R1v3', lastUpdate: '01/03/2025', commits: '90K + 280',  score: 92.0 }
  ];

  // Pagination properties
  currentPage: number = 1;
  totalPages: number = 10; // Example

  constructor() {}

  ngOnInit(): void {
    // Initialization logic if needed.
  }

  onSearch(): void {
    // Implement your search logic here:
    // 1. Use the values of repositoryName, dateFrom, dateTo, licenseType, language, commitsRange
    // 2. Fetch data from API or filter local data
    console.log('Searching with:', {
      repositoryName: this.repositoryName,
      dateFrom: this.dateFrom,
      dateTo: this.dateTo,
      licenseType: this.licenseType,
      language: this.language,
      commitsRange: this.commitsRange
    });
  }

  // Pagination logic
  prevPage(): void {
    if (this.currentPage > 1) {
      this.currentPage--;
      // Trigger data fetch or update for that page
    }
  }

  nextPage(): void {
    if (this.currentPage < this.totalPages) {
      this.currentPage++;
      // Trigger data fetch or update for that page
    }
  }
}
