import { Routes } from '@angular/router';
import { ModelsPageComponent } from './pages/models-page/models-page.component';

export const routes: Routes = [
    { path: '', redirectTo: 'models', pathMatch: 'full' },
    { path: 'models', component: ModelsPageComponent },
];
