import { Routes } from '@angular/router';
import { ModelsPageComponent } from './pages/models-page/models-page.component';
import { DatasetPageComponent } from './pages/datasets-page/datasets-page.component';

export const routes: Routes = [
    { path: '', redirectTo: 'models', pathMatch: 'full' },
    { path: 'models', component: ModelsPageComponent },
    { path: 'datasets', component: DatasetPageComponent },
];
