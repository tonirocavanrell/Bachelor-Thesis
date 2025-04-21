import { ApplicationConfig, importProvidersFrom, provideZoneChangeDetection } from '@angular/core';
import { provideRouter }              from '@angular/router';
import { provideClientHydration, withEventReplay } from '@angular/platform-browser';
import { provideAnimations }          from '@angular/platform-browser/animations';
import { provideHttpClient, withFetch } from '@angular/common/http';

import { FlexLayoutModule }           from '@ngbracket/ngx-layout';
import { MatToolbarModule }           from '@angular/material/toolbar';
import { MatIconModule }              from '@angular/material/icon';
import { provideMomentDateAdapter } from '@angular/material-moment-adapter';
import { Ng5SliderModule } from 'ng5-slider';

import { routes } from './app.routes';

export const appConfig: ApplicationConfig = {
  providers: [
    provideZoneChangeDetection({ eventCoalescing: true }),
    provideRouter(routes),
    provideClientHydration(withEventReplay()),

    provideHttpClient(withFetch()),
    provideAnimations(),

    provideMomentDateAdapter(),
    importProvidersFrom(
      FlexLayoutModule,
      MatToolbarModule,
      MatIconModule,
      Ng5SliderModule
    )
  ]
}
