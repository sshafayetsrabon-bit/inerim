// All Colour Studio rooms: the original five (AI masks) plus rooms built from the designer's Material ID pass.
import { SCENES as AI_SCENES } from './scenes.generated';
import { CHANNEL_SCENES } from './scenes.channels.generated';

export const SCENES = [...AI_SCENES, ...CHANNEL_SCENES];
