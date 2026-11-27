import {registerRoot, Composition} from 'remotion';
import {SunOffLong} from './SunOffLong';

export const RemotionRoot = () => {
	return (
		<Composition
			id="SunOffLong"
			component={SunOffLong}
			durationInFrames={19494}
			fps={30}
			width={1920}
			height={1080}
		/>
	);
};

registerRoot(RemotionRoot);
